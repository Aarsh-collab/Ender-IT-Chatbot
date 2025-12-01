from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
import pymupdf
import io
from app.services.resume_parser import ollamaLLMParser
from app.db import models
from app.core.utils import find_missing
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.chatbot_engine import chatbotLLM
from app.services.job_matcher import ollamaJobMatch
from app.core.jobInfoPuller import load_job_descriptions

router = APIRouter()


@router.post("/jobsearch/{session_id}")
async def jobsearch(session_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.id == session_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="session not found")

    # ---- READ PDF ----
    content = await file.read()
    pdf_stream = io.BytesIO(content)

    try:
        doc = pymupdf.open(stream=pdf_stream, filetype="pdf")
    except Exception:
        raise HTTPException(status_code=400, detail="invalid PDF file")

    resume_text = ""
    for page in doc:
        resume_text += page.get_text()

    # ---- PARSE RESUME ----
    parsed_resume = ollamaLLMParser(resume_text)

    if isinstance(parsed_resume, dict) and parsed_resume.get("error"):
        return {"status": "parser_error", "detail": parsed_resume}

    # ---- FIND MISSING FIELDS ----
    missing = find_missing(parsed_resume)

    # ---- SAVE TO DB ----
    user.parsed = parsed_resume
    user.answers = user.answers or {}
    user.missing = missing
    user.status = "awaiting_missing" if missing else "parsed_complete"

    db.commit()
    db.refresh(user)

    # ---- RETURN ONLY STATE ----
    if missing:
        question = "I parsed your resume. I still need the following missing fields: " + ", ".join(missing)
        response = chatbotLLM(question, parsed_resume, None)
        return {"response": response}

    # ---- NO MISSING FIELDS → TRIGGER JOB MATCH ----
    job_descriptions = load_job_descriptions()

    job_matches = ollamaJobMatch(job_descriptions, parsed_resume)

    question = "Here is the parsed resume and job matches. Create a friendly recruiter-style summary."
    response = chatbotLLM(question, parsed_resume, job_matches)

    return {
        "response": response,
        "matches": job_matches
    }