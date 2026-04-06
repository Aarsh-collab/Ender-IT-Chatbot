from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User, JobListing
from app.core.admin_auth import require_admin

router = APIRouter(
    prefix="/admin/dashboard",
    tags=["Admin Dashboard"],
    dependencies=[Depends(require_admin)],
)


@router.get("/")
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_candidates = db.query(User).count()

    resumes_uploaded = db.query(User).filter(
        User.resume_path.isnot(None)
    ).count()

    active_jobs = db.query(JobListing).filter(
        JobListing.is_active == True
    ).count()

    inactive_jobs = db.query(JobListing).filter(
        JobListing.is_active == False
    ).count()

    return {
        "total_candidates": total_candidates,
        "resumes_uploaded": resumes_uploaded,
        "active_jobs": active_jobs,
        "inactive_jobs": inactive_jobs,
    }