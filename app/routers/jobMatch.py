from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.core.jobInfoPuller import load_job_descriptions
from app.services.job_matcher import ollamaJobMatch
from app.db.database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

class Profile(BaseModel):
    resume: dict

@router.post("/jobMatch")
def jobMatch(profile: Profile, db: Session = Depends(get_db)):
    resume_data = profile.resume

    job_descriptions = load_job_descriptions(db)

    matches = ollamaJobMatch(job_descriptions, resume_data)

    return {"matches": matches}