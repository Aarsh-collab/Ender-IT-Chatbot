from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import models
from app.core.admin_auth import require_admin
from app.schemas.user import UserBase

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin)],
)

@router.get("/sessions", response_model=list[UserBase])
async def list_sessions(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users

@router.get("/sessions/{session_id}")
async def getSession(session_id: str, db: Session=Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == session_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="Session not found")

    return user