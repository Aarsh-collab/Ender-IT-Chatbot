from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import uuid
from app.db import models
from app.db.database import get_db

router = APIRouter()

@router.post("/session")
async def create_session(db: Session = Depends(get_db)):
    session_id = str(uuid.uuid4())

    new_user = models.User(
        id=session_id,
        parsed={},
        answers={},
        status="collecting",
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"session_id": session_id}