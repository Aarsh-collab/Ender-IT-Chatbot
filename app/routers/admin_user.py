from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import cast, String
from typing import Optional
from app.db.database import get_db
from app.db.models import User
from app.schemas.user import UserResponse, UserStatusUpdate
from app.core.admin_auth import require_admin


router = APIRouter(
    prefix="/admin/users",
    tags=["admin-users"],
    dependencies=[Depends(require_admin)],
)


@router.get("/", response_model=list[UserResponse])
def list_users(q: Optional[str] = None, missing: Optional[bool] = None, completed: Optional[bool] = None, db: Session = Depends(get_db)):
    query = db.query(User)

    if q:
        terms = [kw.strip().lower() for kw in q.split(",") if kw.strip()]
        for term in terms:
            ilike_term = f"%{term}%"
            query = query.filter(cast(User.parsed, String).ilike(ilike_term))

    if missing:
        query = query.filter(cast(User.missing, String) != '[]')

    if completed:
        query = query.filter(cast(User.missing, String) == '[]')

    users = query.order_by(User.created_at.desc()).all()
    return users


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/{user_id}")
def delete_user(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    return {"status": "deleted", "user_id": user_id}


@router.patch("/{user_id}/status", response_model=UserResponse)
def update_user_status(user_id: str, body: UserStatusUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.status = body.status
    db.commit()
    db.refresh(user)
    return user
