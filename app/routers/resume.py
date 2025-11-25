from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
import pymupdf
import io
from app.services.resume_parser import ollamaLLMParser
from app.services.job_matcher import ollamaJobMatch
from app.db import models
from app.core.utils import find_missing
from sqlalchemy.orm import Session
import json
from app.db.database import get_db


router = APIRouter()


@router.post("/jobsearch/{session_id}")
async def jobsearch(session_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.id == session_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="session not found")

    content = await file.read()
    pdf_stream = io.BytesIO(content)
    try: 
        doc = pymupdf.open(stream=pdf_stream, filetype="pdf")
    except Exception:
        raise HTTPException(status_code=400, detail="invalid PDF file")

    resume_text = ""
    for page in doc:
        resume_text += page.get_text()

    parsed_resume = ollamaLLMParser(resume_text)

    # If your parser can fail, guard here
    if isinstance(parsed_resume, dict) and parsed_resume.get("error"):
        return {"status": "parser_error", "detail": parsed_resume}

    # Load current jobs PDF → text (simple for now)
    pdf = pymupdf.open("current_jobs/current_jobs.pdf")
    job_text = ""
    for page in pdf:
        job_text += page.get_text()

    # Compute missing fields BEFORE matching
    missing = find_missing(parsed_resume)



    if missing:
        # keep your current JSON response

        user.missing = missing
        db.commit()
        return {
            "session_id": session_id,
            "status": "need_more_info",
            "missing": missing,
            "prompt": f"I couldn't find: {', '.join(missing)}. Please provide them as JSON (e.g., {{\"name\":\"...\", \"email\":\"...\", \"phone_number\":\"...\", \"skills\":[\"Python\",\"SQL\"]}})."
        }

    # if no missing -> do matching
    candidate_str = json.dumps(parsed_resume, ensure_ascii=False)
    matches = ollamaJobMatch(job_text, candidate_str)


    user.parsed=parsed_resume
    user.answers= user.answers or {}         
    user.status="collecting"
    user.missing = missing 



    db.commit()
    db.refresh(user)


    return {
        "session_id": session_id,
        "status": "matched",
        "matches": matches
    }