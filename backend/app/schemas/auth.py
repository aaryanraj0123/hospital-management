from datetime import datetime
from pydantic import EmailStr, Field, field_validator
from app.schemas.common import AppSchema

class UserRegister(AppSchema):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    role: str = "patient"

    @field_validator("password")
    @classmethod
    def strong_pw(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v

    @field_validator("role")
    @classmethod
    def no_admin(cls, v: str) -> str:
        if v == "admin":
            raise ValueError("Cannot self-register as admin")
        return v

class UserLogin(AppSchema):
    email: EmailStr
    password: str

class UserResponse(AppSchema):
    id: str
    email: str
    role: str
    is_active: bool
    first_name: str
    last_name: str
    created_at: datetime

class Token(AppSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenWithUser(Token):
    user: UserResponse
