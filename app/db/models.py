from app.db.database import Base
import uuid
from sqlalchemy import Column, String, JSON, ForeignKey, DateTime, Text, Integer, Boolean, LargeBinary
from sqlalchemy.sql import func

class User(Base):
    __tablename__ = "users"

    # Use UUID strings for IDs since the app is passing string UUIDs
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))

    status = Column(String, default="collecting")
    name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    skills = Column(JSON, default=list)
    work_experience = Column(JSON, default=list)

    # Store structured data as real JSON instead of stringifying
    parsed = Column(JSON, nullable=True)
    summary = Column(Text, nullable=True)
    answers = Column(JSON, default=dict)
    missing = Column(JSON, default=list)

    # Time logic for future matching
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Resume storing logic
    resume_path = Column(LargeBinary, nullable=True)
    resume_filename = Column(String, nullable=True)



class FollowUp(Base):
    __tablename__ = "follow_ups"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)  # "user" or "assistant"
    message = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class JobListing(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, default="")
    company = Column(String, default="")
    location = Column(String, default="")
    description = Column(Text, default="")
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    apply_url = Column(String, nullable=True)

