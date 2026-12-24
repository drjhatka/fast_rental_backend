from pydantic import BaseModel, EmailStr, Field


class AccessToken(BaseModel):
    access_token: str
    token_type:  str
    
class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"



class TokenData(BaseModel):
    username: str | None = None
    email:str | None = None
    role: str = "USER"

class RefreshIn(BaseModel):
    refresh_token: str
