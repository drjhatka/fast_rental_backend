from pydantic import BaseModel, ConfigDict, EmailStr, Field
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "ADMIN"
    CUSTOMER = "CUSTOMER"
    STAFF = "STAFF"
    MANAGER = "MANAGER"

class RegisterIn(BaseModel):
    """Public self-service signup body — does not accept role or address_id."""
    email:      EmailStr
    hashed_password:   str       = Field(min_length=8, max_length=72)
    username:   str | None = Field(default=None, max_length=50)
    first_name: str       = Field(max_length=50)
    last_name:  str | None = Field(default=None, max_length=50)
    role: str  = Field()
# ── Create ──────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email:        EmailStr
    password:     str            = Field(min_length=8, max_length=72)
    username:     str | None            = Field(default=None, max_length=50)
    first_name:   str                   = Field(max_length=50)
    last_name:    str | None            = Field(default=None, max_length=50)
    role:         str                   = Field(max_length=20)
    must_reset_password: bool           = Field(default=True)



# ── Update ───────────────────────────────────────────────────────────────

class UserUpdateMe(BaseModel):
    """User updates their own profile — no role, no address, no password."""
    email:        EmailStr | None = None
    username:     str | None = Field(default=None, max_length=50)
    first_name:   str | None = Field(default=None, max_length=50)
    last_name:    str | None = Field(default=None, max_length=50)
    image_path:   str | None = Field(default=None, max_length=50)


class UserUpdateAdmin(BaseModel):
    """Admin can change anything, including role and password."""
    email:        EmailStr | None = None
    password:     str | None = Field(default=None, min_length=8, max_length=72)
    username:     str | None = Field(default=None, max_length=50)
    first_name:   str | None = Field(default=None, max_length=50)
    last_name:    str | None = Field(default=None, max_length=50)
    role:         str | None = Field(default=None, max_length=20)
    image_path:   str | None = Field(default=None, max_length=50)
    address_id:   int | None = None


class UserPasswordChange(BaseModel):
    current_password: str
    new_password:     str = Field(min_length=8, max_length=72)


# ── Read ─────────────────────────────────────────────────────────────────

class UserOut(BaseModel):
    """Response shape — no hashed_password"""
    user_account_id:        int
    email:                  EmailStr
    username:               str|None =None
    role:                   str
    first_name:             str
    last_name:              str | None =None
    #image_path:   str | None
    #address_id:   int | None = None

    model_config = ConfigDict(from_attributes=True)


class UserListOut(BaseModel):
    items:  list[UserOut]
    total:  int
    limit:  int
    offset: int
    
class RegisterResult(str, Enum):
    OK = "ok"
    EMAIL_TAKEN = "email_taken"
    USERNAME_TAKEN = "username_taken"
    INVALID_ROLE = "invalid_role"
    DB_ERROR = "db_error"

