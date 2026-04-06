from fastapi import APIRouter, HTTPException, Depends
from app.core.jobInfoPuller import load_job_descriptions
from app.services.job_matcher import ollamaJobMatch
from app.db import models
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
    except Exception as e:
        print(f"chatbotLLM error: {e}")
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

    job_query_title = None
    if action == "JOB_QUERY":
        # Canonical field from the LLM prompt
        job_query_title = (answer.get("fields") or {}).get("job_query")
        print("DEBUG JOB_QUERY action triggered")
        print("DEBUG raw fields from LLM:", answer.get("fields"))
        print("DEBUG extracted job_query_title (pre-normalize):", job_query_title)

        # Safe fallback: use user text ONLY if job_query is missing
        if not job_query_title:
            job_query_title = text

        # Normalize a bit so “roles/?” doesn’t poison matching
        if isinstance(job_query_title, str):
            job_query_title = job_query_title.strip().rstrip("/").strip()
        print("DEBUG normalized job_query_title:", job_query_title)

    # --- 8. Whitelist + normalize mergeable fields ---
    allowed = {
        # identity
        "name",
        "email",
        "phone",
        "phone_number",

        # skills & experience
        "skills",
        "work_experience",   # list[dict]

        # summary / metadata
        "summary",
    }
    raw_fields = answer.get("fields") or {}

    fields = {k: v for k, v in raw_fields.items() if k in allowed}

    # Normalize skills string -> list
    if "skills" in fields and isinstance(fields["skills"], str):
        fields["skills"] = [
            s.strip() for s in fields["skills"].split(",") if s.strip()
        ]

    # Normalize work_experience
    # Expected shape: list[dict]
    if "work_experience" in fields:
        we = fields["work_experience"]

        # If LLM returns a single dict, wrap it
        if isinstance(we, dict):
            we = [we]

        # If LLM returns something invalid, drop it
        if not isinstance(we, list):
            we = []

        cleaned_we = []
        for item in we:
            if not isinstance(item, dict):
                continue

            cleaned_we.append({
                "company": item.get("company"),
                "role": item.get("role"),
                "start": item.get("start"),
                "end": item.get("end"),
                "description": item.get("description"),
            })

        if cleaned_we:
            fields["work_experience"] = cleaned_we
        else:
            fields.pop("work_experience", None)

    # Normalize name / email / phone
    if "name" in fields and isinstance(fields["name"], str):
        fields["name"] = fields["name"].strip()

    if "email" in fields and isinstance(fields["email"], str):
        fields["email"] = fields["email"].strip().lower()

    # Unify phone_number -> phone
    if "phone_number" in fields and "phone" not in fields:
        fields["phone"] = fields.pop("phone_number")

    if "phone" in fields and isinstance(fields["phone"], str):
        fields["phone"] = fields["phone"].strip()

    # Normalize summary
    if "summary" in fields and isinstance(fields["summary"], str):
        fields["summary"] = fields["summary"].strip()

    # Clean out placeholder / unset values so we don't overwrite good data
    cleaned_fields = {}
    for k, v in fields.items():
        # Ignore obvious placeholder strings
        if isinstance(v, str) and v.strip().lower() in {
            "not provided", "unset", "unknown", "n/a", "none"
        }:
            continue
        # Ignore empty lists
        if isinstance(v, list) and len(v) == 0:
            continue
        # Ignore preference-style dicts that are explicitly unset
        if isinstance(v, dict) and v.get("status") == "unset":
            continue
        # Ignore pure nulls / empty strings
        if v is None:
            continue
        cleaned_fields[k] = v

    fields = cleaned_fields

    # --- 9. Auto-merge high-confidence fields into user.answers ---
    # We now always merge extracted canonical fields when present.
    should_merge = bool(fields)

    if should_merge:
        existing = user.answers or {}

        for k, v in fields.items():
            if k not in existing:
                # New field entirely – safe to add
                existing[k] = v
                continue

            old = existing[k]

            # Decide if the old value is basically "missing"
            old_is_placeholder = False
            if isinstance(old, str) and old.strip().lower() in {
                "not provided", "unset", "unknown", "n/a", "none"
            }:
                old_is_placeholder = True
            elif old is None or old == "":
                old_is_placeholder = True
            elif isinstance(old, list) and len(old) == 0:
                old_is_placeholder = True
            elif isinstance(old, dict) and old.get("status") == "unset":
                old_is_placeholder = True

            # Only overwrite if the old value is missing-ish
            if old_is_placeholder:
                existing[k] = v
            # else: keep the existing, more trusted value

        user.answers = existing

        # Also merge into merged_profile before recomputing missing
        merged_profile.update(existing)

    # --- 9b. Materialize canonical fields on User ---
    # These are stable, app-facing fields and should be updated
    # whenever we gain high-confidence information.
    if should_merge:
        if "name" in fields:
            user.name = fields["name"]
        if "email" in fields:
            user.email = fields["email"]
        if "phone" in fields:
            user.phone = fields["phone"]
        if "skills" in fields:
            user.skills = fields["skills"]
        if "work_experience" in fields:
            user.work_experience = fields["work_experience"]
        if "summary" in fields:
            user.summary = fields["summary"]

    # --- 10. Recompute merged profile AFTER merge ---
    merged_profile = {
        **(user.parsed or {}),
        **(user.answers or {}),
    }

    # Materialize canonical top-level fields (only if present, so we don't overwrite with None)
    if user.name:
        merged_profile["name"] = user.name
    if user.email:
        merged_profile["email"] = user.email
    if user.phone:
        merged_profile["phone"] = user.phone
    if user.skills:
        merged_profile["skills"] = user.skills
    if user.work_experience:
        merged_profile["work_experience"] = user.work_experience
    if user.summary:
        merged_profile["summary"] = user.summary

    # Keep profile schema clean: phone_number is legacy, phone is canonical
    if "phone_number" in merged_profile and "phone" in merged_profile:
        merged_profile.pop("phone_number", None)

    
    # --- 12. Decide branch: JOB_QUERY / MATCH / COMPANY_QA / REPLY ---
    if action == "JOB_QUERY":
        branch = "JOB_QUERY"
        user.status = "reply"

    elif action == "MATCH":
        branch = "MATCH"
        user.status = "matched"

    elif action == "COMPANY_QA":
        branch = "COMPANY_QA"
        user.status = "reply"

    else:
        branch = "REPLY"
        user.status = "reply"

    # --- 13. JOB_QUERY branch (job availability questions) ---
    if branch == "JOB_QUERY":

        jobs = load_job_descriptions(db)
        print("DEBUG job count loaded from DB:", len(jobs) if jobs else 0)
        
        if not jobs:
            reply_text = (
                "We don’t have any job listings loaded right now. "
                "You can check back later or upload your resume if you’d like."
            )
        else:
            query = (job_query_title or "").lower()

            if not query or len(query) < 2:
                reply_text = "What role are you looking for? (Example: business analyst, software engineer, data scientist)"
                db.add(models.FollowUp(user_id=session_id, role="assistant", message=reply_text))
                db.commit()
                return {
                    "session_id": session_id,
                    "status": user.status,
                    "reply": reply_text,
                    "still_missing": [],
                }
            
            matched = []
            for j in jobs:
                print("DEBUG checking job raw object:", j)
                # Support dicts, ORM JobListing rows, or pre-stringified items
                if isinstance(j, dict):
                    title_raw = j.get("title")
                    desc_raw = j.get("description")
                    company_raw = j.get("company")
                    apply_url_raw = j.get("apply_url")
                else:
                    # SQLAlchemy model (JobListing) or other object
                    title_raw = getattr(j, "title", None)
                    desc_raw = getattr(j, "description", None)
                    company_raw = getattr(j, "company", None)
                    apply_url_raw = getattr(j, "apply_url", None)

                title = str(title_raw or "").lower()
                description = str(desc_raw or "").lower()
                print("DEBUG job title:", title)
                print("DEBUG job description (first 100):", description[:100])

                if query:
                    print("DEBUG match check — query:", query)
                    print("DEBUG title contains query:", query in title)
                    print("DEBUG description contains query:", query in description)

                if query and (query in title or query in description):
                    matched.append({
                        "title": title_raw or "Unknown role",
                        "company": company_raw or "Unknown company",
                        "apply_url": apply_url_raw,
                        "description": desc_raw or "",
                    })

            print("DEBUG total matched jobs:", len(matched))

            if matched:
                lines = []
                for j in matched[:5]:
                    title = j.get("title", "Unknown role")
                    company = j.get("company", "Unknown company")
                    apply_url = j.get("apply_url")

                    if apply_url:
                        lines.append(f"{title} @ {company}\nApply: {apply_url}")
                    else:
                        lines.append(f"{title} @ {company}")

                reply_text = (
                    f"Yes — here are some roles that match:\n\n"
                    + "\n\n".join(lines)
                    + "\n\nIf you want, you can upload your resume and I’ll check fit."
                )
                
            else:
                reply_text = (
                    "We don’t have any roles matching that right now. "
                    "You can upload your resume and I’ll still check for close fits."
                )

    # --- 14. MATCH branch (job matching) ---
    if branch == "MATCH":
        job_descriptions = load_job_descriptions(db)
        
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
        "still_missing": [],
    }