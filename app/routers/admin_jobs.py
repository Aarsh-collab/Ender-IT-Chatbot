from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db.models import JobListing
from app.schemas.job_schema import JobCreate, JobResponse
from app.core.admin_auth import require_admin

router = APIRouter(
    prefix="/admin/jobs",
    tags=["Jobs"],
    dependencies=[Depends(require_admin)],
)


# Create Jobs endpoint
@router.post("", status_code=201)
def create_jobs(job: JobCreate, db: Session = Depends(get_db)):
    new_job = JobListing(**job.model_dump())

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return new_job


# List jobs endpoint
@router.get("", response_model=List[JobResponse])
async def list_jobs(db: Session = Depends(get_db)):
    return db.query(JobListing).order_by(JobListing.created_at.desc()).all()


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(JobListing).filter(JobListing.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="No job found")

    return job


# Delete jobs enpoint
@router.delete("/{job_id}")
async def delete_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(JobListing).filter(JobListing.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="No job found")

    db.delete(job)
    db.commit()

    return {"success": True, "message": "Job deleted"}


# update job
@router.put("/{job_id}", response_model=JobResponse)
async def update_job(job_id: str, job: JobCreate, db: Session = Depends(get_db)):
    existing_job = db.query(JobListing).filter(JobListing.id == job_id).first()

    if not existing_job:
        raise HTTPException(status_code=404, detail="No job found")

    for key, value in job.model_dump().items():
        setattr(existing_job, key, value)

    db.commit()
    db.refresh(existing_job)

    return existing_job
