from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from sqlalchemy import select
from typing import Annotated
from sqlalchemy.exc import IntegrityError
from app.models.user import UserAccount as User

from app.schemas.user       import UserCreate, UserOut, RegisterIn
from app.auth.auth          import (verify_password, 
                                    create_access_token, 
                                    create_refresh_token, 
                                    get_password_hash,
                                    
                                    )
from app.utils.auth         import raiseAuthException
from app.database           import get_db
from app.config             import settings 
from app.schemas.auth       import TokenPair

secret_key = settings.JWT_SECRET_KEY
jwt_algorithm = settings.ALGORITHM


router = APIRouter(prefix="/auth", tags=["auth"])

#  Login route for access token....
@router.post("/token", response_model=TokenPair)
def login( form: Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[Session, Depends(get_db)]):
    # OAuth2PasswordRequestForm has no `email` field — clients send the
    # email in `username`. Swagger UI works.
    user = db.scalar(select(User).where(User.email == form.username))

    # if user is null or if the password doesnt match throw error
    # else return access and refresh token
    if user is None or not verify_password(form.password, user.hashed_password):
        raiseAuthException("Incorrect email or password")

    access_token = create_access_token(str(user.id), user.email, user.role)
    refresh_token = create_refresh_token(str(user.id), user.email, user.role)

    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token
    )




#  Register user ------
@router.post("/register", response_model=UserOut)
def register_user(
    body: RegisterIn,

    db: Annotated[Session, Depends(get_db)],
):
    # 1. Uniqueness — email is required and unique
    if db.scalar(select(User.id).where(User.email == body.email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Email already registered")

    # 2. Uniqueness — username is optional but still unique when present
    if body.username and db.scalar(
        select(User.id).where(User.username == body.username)
    ):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Username already taken")

    # 3. Create — role hard-coded, NEVER taken from the request body
    user = User(
        email=body.email,
        username=body.username,
        first_name=body.first_name,
        last_name=body.last_name,
        hashed_password=get_password_hash(body.hashed_password),
        role="USER",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Email or username already in use")

    db.refresh(user)
    return user