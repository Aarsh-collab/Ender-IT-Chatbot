from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime



class UserBase(BaseModel):
    id: str

    # Canonical identity
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    # Profile data
    skills: Optional[List[str]] = None
    work_experience: Optional[List[Dict]] = None
    summary: Optional[str] = None

    # System metadata
    missing_fields: Optional[List[str]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserResponse(UserBase):
    pass


class UserStatusUpdate(BaseModel):
    status: str
