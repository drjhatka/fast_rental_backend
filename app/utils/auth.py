from fastapi import  HTTPException, status
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def raiseAuthException(
        details:str, 
        status_code: int= status.HTTP_401_UNAUTHORIZED, 
        headers:dict[str, str] | None = None
        ):
    raise HTTPException(
            detail=details,
            status_code= status_code,
            headers= {"WWW-Authenticate":"Bearer"} if headers is None else headers
        )

def get_password_hash(password):
    return password_hash.hash(password)