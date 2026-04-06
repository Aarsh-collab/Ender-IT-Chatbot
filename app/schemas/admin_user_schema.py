from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime

class AdminUserResponse(BaseModel):
    id: str
    answers: Optional[Dict]
    parsed: Optional[Dict]
    missing_fields: Optional[List[str]]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True