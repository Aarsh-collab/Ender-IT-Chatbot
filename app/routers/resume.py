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
from app.services.answer_merger import merge_parsed_into_answers
from app.services.summarizer import summarizer

router = APIRouter()


@router.post("/jobsearch/{session_id}")
async def jobsearch(session_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.id == session_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="session not found")
    
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # ---- READ PDF ----
    content = await file.read()
    pdf_stream = io.BytesIO(content)
    
    # ---- SAVE PDF TO DATABASE ----    
    user.resume_path = content
    user.resume_filename = file.filename if hasattr(file, "filename") else "resume.pdf"

    try:
        doc = pymupdf.open(stream=pdf_stream, filetype="pdf")
    except Exception:
        raise HTTPException(status_code=400, detail="invalid PDF file")

    resume_text = ""
    for page in doc:
        resume_text += page.get_text()

    # ---- PARSE RESUME ----
    parsed_resume = ollamaLLMParser(resume_text)
    summary_msg = summarizer(resume_text)
    summary = summary_msg.content if hasattr(summary_msg, "content") else str(summary_msg)

    if isinstance(parsed_resume, dict) and parsed_resume.get("error"):
        return {"status": "parser_error", "detail": parsed_resume}

    # ---- FIND MISSING FIELDS ----
    missing = find_missing(parsed_resume)

    # ---- SAVE TO DB (MERGE PARSED → ANSWERS) ----
    merged_answers = merge_parsed_into_answers(user.answers, parsed_resume)
    user.summary = summary
    user.parsed = parsed_resume
    user.answers = merged_answers
    user.missing = missing
    user.status = "awaiting_missing" if missing else "parsed_complete"

    db.commit()
    db.refresh(user)

    # ---- RETURN ONLY STATE ----
    if missing:
        response = chatbotLLM(
            question="I just uploaded my resume.",
            parsed_resume=parsed_resume,
            context=None
        )
        return {"response": response}


    # ---- LOAD JOB DESCRIPTIONS FROM DB HELPER ----
    job_descriptions = load_job_descriptions(db)

    job_matches = ollamaJobMatch(job_descriptions, parsed_resume)

    response = chatbotLLM(
        text="I just uploaded my resume.",
        profile=merged_answers,
        context=job_matches
    )

    return {
        "response": response,
        "matches": job_matches
    }

from fastapi.responses import Response

@router.get("/download/{session_id}")
async def download_resume(session_id: str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == session_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="Session not found")

    if not user.resume_path:
        raise HTTPException(status_code=404, detail="No resume stored for this user")

    return Response(
        content=user.resume_path,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={user.resume_filename or 'resume.pdf'}"
        }
    )