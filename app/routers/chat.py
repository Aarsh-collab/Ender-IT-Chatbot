from fastapi import APIRouter, HTTPException, Depends
import pymupdf
from app.services.job_matcher import ollamaJobMatch
from app.db import models
from app.core.utils import find_missing
from sqlalchemy.orm import Session
import json
from app.db.database import get_db
from app.services.chatbot_engine import chatbotLLM
from app.services.company_info_engine import ollamaInfo
from pydantic import BaseModel

class FollowUpMessage(BaseModel):
    message: str
    role: str = 'user'

router = APIRouter()

@router.post("/chat/{session_id}")
async def chat(session_id: str, body: FollowUpMessage, db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.id == session_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="session not found")

    role = (body.role or "user").strip().lower()
    if role not in ("user", "assistant"):
        role = "user"
    text = body.message


    follow_up = models.FollowUp(
        user_id=session_id,
        role=role,
        message=text
    )
    db.add(follow_up)
    db.commit()
    context = []


    rows = (
        db.query(models.FollowUp.role, models.FollowUp.message, models.FollowUp.created_at)
        .filter(models.FollowUp.user_id == session_id)
        .order_by(models.FollowUp.created_at.desc())
        .limit(16)
        .all()
    )

    rows = list(reversed(rows))


    # Build plain text transcript for conversational context
    context_lines = []
    for r_role, message, _ts in rows:
        if not message:
            continue
        msg = message.strip()
        if len(msg) > 800:
            msg = msg[:800] + "…"
        speaker = "User" if r_role == "user" else "Assistant"
        context_lines.append(f"{speaker}: {msg}")
    context = "\n".join(context_lines)

    merged_profile = {**(user.parsed or {}), **(user.answers or {})}
    answer = chatbotLLM(text, merged_profile, context)

    # --- robust merge of confident fields ---
    if not isinstance(answer, dict):
        answer = {"message": "Say that again?", "fields": {}, "confidence": 0.0, "action": "REPLY"}
    
    # Extract fields and confidence safely
    fields = (answer.get("fields") or {})
    try:
        conf = float(answer.get("confidence") or 0.0)
    except Exception:
        conf = 0.0

    # Whitelist acceptable keys only
    allowed = {"name", "email", "phone_number", "skills", "work_experience", "preferences"}
    fields = {k: v for k, v in fields.items() if k in allowed}

    # Normalize skills "a, b, c" -> ["a","b","c"]
    if "skills" in fields and isinstance(fields["skills"], str):
        fields["skills"] = [s.strip() for s in fields["skills"].split(",") if s.strip()]

    # Auto-merge if confident
    if fields and conf >= 0.80:
        user.answers = {**(user.answers or {}), **fields}

    # Recompute missing from the MERGED VIEW (parsed + answers)
    
    user.missing = find_missing(merged_profile)
    db.commit()



    reply_text = answer.get("message")


    # If still missing, set to ASK
    action = (answer.get("action") or "REPLY").strip().upper()

    if user.missing:
        user.status = "collecting"
        branch = "ASK"
    else:
        if action == "MATCH":
            branch = "MATCH"
            
        elif action == "COMPANY_QA":
            branch = "COMPANY_QA"
        else: 
            branch = "REPLY"

    # Ask Branch
    if branch == "ASK":
        reply_text = answer.get("message") 
        user.status = "collecting"


    #Job Match Branch
    elif branch == "MATCH":
        
        
        try:
            pdf = pymupdf.open("current_jobs/current_jobs.pdf")
            job_text = "".join(p.get_text() for p in pdf)
        except Exception:
            job_text = "No jobs currently available."

        matches = ollamaJobMatch(job_text, json.dumps(merged_profile))
        top = matches.get("matches", [])[:3]
        lines = []
        for m in top:
            if not isinstance(m, dict):
                continue
            title = str(m.get("job_title"))
            company = str(m.get("company"))

            try: 
                score = float(m.get("score") or 0.0)
            except Exception:
                score = 0.0

            lines.append(f"{title} @ {company} (score: {score:.2f})")
        if lines:
            reply_text = "Matches:\n" + "\n".join(lines)
        else:
            reply_text = "Sorry, no strong matches found right now. Try again later."

        user.status = "matched"

    # Company QA branch
    elif branch == "COMPANY_QA":
        info = ollamaInfo(text)

        reply_text = info.get("answer", str(info)) if isinstance(info, dict) else str(info)

        user.status = "reply"
    else:
        reply_text = answer.get("message")
        user.status = "reply"

    # Persist assistant turn and state
    db.add(models.FollowUp(user_id=session_id, role="assistant", message=reply_text))
    db.commit()

    # Return a useful payload to the client
    return {
        "session_id": session_id,
        "status": user.status,
        "reply": reply_text,
        "still_missing": user.missing
    }