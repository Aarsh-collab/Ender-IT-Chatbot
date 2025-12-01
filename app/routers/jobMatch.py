from fastapi import APIRouter
from pydantic import BaseModel
from app.core.jobInfoPuller import load_job_descriptions
from app.services.job_matcher import ollamaJobMatch

router = APIRouter()

class Profile(BaseModel):
    resume: dict

@router.post("/jobMatch")
def jobMatch(profile: Profile):
    resume_data = profile.resume

    job_descriptions = load_job_descriptions()

    matches = ollamaJobMatch(job_descriptions, resume_data)

    return {"matches": matches}