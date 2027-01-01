from typing import Annotated
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import get_db 
from app.auth.auth import require_role
from app.models.user import UserAccount as User
from fastapi import APIRouter, Depends, Query,HTTPException
from app.schemas.user import UserListOut, UserRole, UserOut, UserCreate, RegisterResult
from app.services.user_service import register_user

router = APIRouter(prefix="/users", tags=["users"])



@router.get("", response_model= UserListOut)
def get_all_users(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_role(UserRole.ADMIN.value))],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):

    total = db.scalar(select(func.count()).select_from(User)) or 0
    users = db.scalars(
        select(User).order_by(User.user_account_id).offset(skip).limit(limit)
    ).all()
    return UserListOut(items=users, total=total, limit=limit, offset=skip)

@router.post("/register", status_code=201, response_model=UserOut)
def user_signup(body: UserCreate, db: Session = Depends(get_db)):
    result, user = register_user(db,body, must_reset_password=False)
    
# register_user(db,body, must_reset_password=False)
    
    if result != RegisterResult.OK:
        raise {
            RegisterResult.EMAIL_TAKEN:    HTTPException(409, "Email already registered"),
            RegisterResult.USERNAME_TAKEN: HTTPException(409, "Username already taken"),
            RegisterResult.DB_ERROR:       HTTPException(500, "Registration failed"),
        }.get(result, HTTPException(400, "Registration failed"))
    return user

