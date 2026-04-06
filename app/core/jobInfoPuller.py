from sqlalchemy.orm import Session
from app.db.models import JobListing

def load_job_descriptions(db: Session):
    """
    Pull full job records from the database.
    Returns a list of JobListing ORM objects.
    """
    return db.query(JobListing).order_by(JobListing.created_at.desc()).all()
