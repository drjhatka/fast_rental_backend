from typing import Annotated
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import get_db 
from app.auth.auth import require_role
from app.models.user import User
from fastapi import APIRouter, Depends, Query
from app.schemas.user import UserListOut, UserRole


router = APIRouter(prefix="/users", tags=["users"])



@router.get("", response_model= UserListOut)
def get_all_users(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_role(UserRole.ADMIN))],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):

    total = db.scalar(select(func.count()).select_from(User)) or 0
    users = db.scalars(
        select(User).order_by(User.id).offset(skip).limit(limit)
    ).all()
    return UserListOut(items=users, total=total, limit=limit, offset=skip)
   
   
   

