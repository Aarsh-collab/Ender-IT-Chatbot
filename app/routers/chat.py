from fastapi import APIRouter, HTTPException, Depends
from app.core.jobInfoPuller import load_job_descriptions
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
    role: str = "user"


router = APIRouter()


@router.post("/chat/{session_id}")
async def chat(session_id: str, body: FollowUpMessage, db: Session = Depends(get_db)):

    # --- 1. Load user/session ---
    user = db.query(models.User).filter(models.User.id == session_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="session not found")

    # --- 2. Normalize role + text ---
    role = (body.role or "user").strip().lower()
    if role not in ("user", "assistant"):
        role = "user"

    text = (body.message or "").strip()

    # --- 3. Persist the user's message as a FollowUp row ---
    follow_up = models.FollowUp(
        user_id=session_id,
        role=role,
        message=text
    )
    db.add(follow_up)
    db.commit()

    # --- 4. Build conversational context (last 16 turns) ---
    rows = (
        db.query(models.FollowUp.role, models.FollowUp.message, models.FollowUp.created_at)
        .filter(models.FollowUp.user_id == session_id)
        .order_by(models.FollowUp.created_at.desc())
        .limit(16)
        .all()
    )
    rows = list(reversed(rows))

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

    # --- 5. Build initial merged_profile (parsed + answers) BEFORE this turn ---
    merged_profile = {**(user.parsed or {}), **(user.answers or {})}

    # --- 6. Call main chatbot LLM safely ---
    try:
        answer = chatbotLLM(text, merged_profile, context)
    except Exception:
        answer = None

    if not isinstance(answer, dict):
        answer = {
            "message": "Sorry, something glitched on my side. Say that again?",
            "fields": {},
            "confidence": 0.0,
            "action": "REPLY",
        }

    # --- 7. Extract safe pieces from LLM answer ---
    reply_text = answer.get("message") or "Okay."
    raw_fields = answer.get("fields") or {}

    try:
        conf = float(answer.get("confidence") or 0.0)
    except Exception:
        conf = 0.0

    action = (answer.get("action") or "REPLY").strip().upper()

    # --- 8. Whitelist + normalize mergeable fields ---
    allowed = {
        "name", "email", "phone_number", "skills", "work_experience", "preferences",
        "visa_status", "salary_expectation", "desired_location", "availability",
        "experience_level", "work_authorization"
    }
    raw_fields = answer.get("fields") or {}

    # If the LLM put things like salary_expectation, visa_status, etc.
    # inside a nested "preferences" object, hoist them up so that
    # find_missing() can see them on the top-level profile.
    prefs = raw_fields.get("preferences") or {}
    if isinstance(prefs, dict):
        for key in (
            "visa_status",
            "salary_expectation",
            "desired_location",
            "availability",
            "experience_level",
            "work_authorization",
        ):
            if key not in raw_fields and key in prefs:
                raw_fields[key] = prefs[key]

    fields = {k: v for k, v in raw_fields.items() if k in allowed}

    # Normalize skills string -> list
    if "skills" in fields and isinstance(fields["skills"], str):
        fields["skills"] = [
            s.strip() for s in fields["skills"].split(",") if s.strip()
        ]

    # --- 9. Auto-merge high-confidence fields into user.answers ---
    if fields and conf >= 0.80:
        user.answers = {**(user.answers or {}), **fields}

    # --- 10. Recompute merged profile AFTER merge ---
    merged_profile = {**(user.parsed or {}), **(user.answers or {})}

    # --- 11. Recompute missing fields based on latest merged profile ---
    user.missing = find_missing(merged_profile)

    # --- 12. Decide branch: ASK / MATCH / COMPANY_QA / REPLY ---
    # Missing info ALWAYS wins – we keep collecting until profile is complete.
    if user.missing:
        branch = "ASK"
        user.status = "collecting"
    else:
        if action == "MATCH":
            branch = "MATCH"
            user.status = "matched"
        elif action == "COMPANY_QA":
            branch = "COMPANY_QA"
            user.status = "reply"
        else:
            branch = "REPLY"
            user.status = "reply"

    # We’ll override reply_text inside each branch if needed
    # ASK just uses reply_text as-is.
    # MATCH and COMPANY_QA may replace it.

    # --- 13. ASK branch (still gathering info) ---
    if branch == "ASK":
        # Use the LLM-generated question as-is, user.missing is already updated.
        reply_text = reply_text

    # --- 14. MATCH branch (job matching) ---
    elif branch == "MATCH":
        job_descriptions = load_job_descriptions()

        if not job_descriptions:
            reply_text = (
                "I don't have any jobs loaded right now, so I can't match you yet. "
                "Try again later or upload a different resume."
            )
        else:
            # Call matcher safely
            try:
                profile_json = json.dumps(merged_profile, ensure_ascii=False)
                matches = ollamaJobMatch(job_descriptions, profile_json)
            except Exception:
                matches = None

            match_list = []
            if isinstance(matches, dict):
                match_list = matches.get("matches", [])
            if not isinstance(match_list, list):
                match_list = []

            top = match_list[:3]
            lines = []
            for m in top:
                if not isinstance(m, dict):
                    continue

                title = str(m.get("job_title") or "Unknown role")
                company = str(m.get("company") or "Unknown company")
                try:
                    score = float(m.get("score") or 0.0)
                except Exception:
                    score = 0.0

                lines.append(f"{title} @ {company} (score: {score:.2f})")

            if lines:
                reply_text = "Matches:\n" + "\n".join(lines)
            else:
                reply_text = (
                    "Sorry, I couldn't find any strong matches yet. "
                    "You can refine your preferences or try again later."
                )

        user.status = "matched"

    # --- 15. COMPANY_QA branch (company / policy questions) ---
    elif branch == "COMPANY_QA":
        info = ollamaInfo(text)

        if isinstance(info, dict):
            reply_text = info.get("answer", str(info))
        else:
            reply_text = str(info)

        user.status = "reply"

    # --- 16. Default REPLY branch ---
    else:
        # Just use the LLM's reply_text
        reply_text = reply_text
        user.status = "reply"

    # --- 17. Persist assistant turn + final state ---
    db.add(models.FollowUp(user_id=session_id, role="assistant", message=reply_text))
    db.commit()

    # --- 18. Response payload to frontend ---
    return {
        "session_id": session_id,
        "status": user.status,
        "reply": reply_text,
        "still_missing": user.missing,
    }