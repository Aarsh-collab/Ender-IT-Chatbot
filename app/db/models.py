from app.db.database import Base
from sqlalchemy import Column, String, JSON
import uuid
from sqlalchemy import Column, String, JSON, ForeignKey, DateTime
from sqlalchemy.sql import func

class User(Base):
    __tablename__ = "users"

    # Use UUID strings for IDs since the app is passing string UUIDs
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))

    status = Column(String, default="collecting")

    # Store structured data as real JSON instead of stringifying
    parsed = Column(JSON, nullable=False)
    answers = Column(JSON, default=dict)
    missing = Column(JSON, default=list)

class FollowUp(Base):
    __tablename__ = "follow_ups"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)  # "user" or "assistant"
    message = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


