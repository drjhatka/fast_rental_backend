from datetime import  datetime, timedelta, timezone
from typing import Annotated, Any, Literal
import jwt
from pwdlib import PasswordHash

from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.config import settings 
from app.models.user import UserAccount
from app.schemas.auth import TokenData, TokenPair

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

TokenType = Literal["access", "refresh"]   

_CRED_EXC = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)

password_hash = PasswordHash.recommended()




def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

def create_token( subject: str, email:str, role:str, token_type: TokenType, expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "email": email,
        "role": role,                
        "type": token_type,          
        "iat": now,
        "exp": now + expires_delta,
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM)
    

def decode_token(token: str) -> dict[str, Any]:
    """Raise jwt.PyJWTError on invalid / expired / tampered tokens."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        print("payload-->",payload)
        return payload
    except jwt.PyJWTError as e:
        print(f"JWT Error ({type(e).__name__}): {e}")
        raise e

def create_access_token(sub: str, email:str, role:str ) -> str:
    return create_token(
        subject=sub,
        email=email, 
        role=role,
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

def create_refresh_token(sub:str, email:str, role:str) -> str:
    return create_token(
        subject=sub,
        email=email, 
        role=role,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )

def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> UserAccount:
    try:
        payload = decode_token(token)
        #print(payload.get("sub"))
        if payload.get("type") != "access":
            raise _CRED_EXC
        user_id_pk = str(payload.get("sub")) #extract email from token if access token
        
    except (jwt.PyJWTError, KeyError, ValueError):    
        print(token)       
        raise _CRED_EXC
    user =  db.get(UserAccount, user_id_pk) # fetch user from the database
    if user is None:
        raise _CRED_EXC # raise credential exception on user being null
    return user

CurrentUser = Annotated[UserAccount, Depends(get_current_user)]

def require_role(*roles: str):
    """Dependency : require_role"""
    def checker(current_user: CurrentUser) -> UserAccount:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission Denied",
            )
        return current_user
    return checker