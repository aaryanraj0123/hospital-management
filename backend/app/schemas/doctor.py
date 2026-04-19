from datetime import datetime
from pydantic import Field
from app.schemas.common import AppSchema
from app.schemas.auth import UserResponse

class DoctorCreate(AppSchema):
    specialization: str = Field(min_length=2, max_length=200)
    license_number: str = Field(min_length=5, max_length=100)
    bio: str | None = None
    years_of_experience: int = Field(default=0, ge=0, le=60)
    consultation_fee: int = Field(default=0, ge=0)
    department_id: str | None = None

class DoctorUpdate(AppSchema):
    specialization: str | None = None
    bio: str | None = None
    years_of_experience: int | None = Field(default=None, ge=0, le=60)
    consultation_fee: int | None = Field(default=None, ge=0)
    is_available: bool | None = None
    department_id: str | None = None

class DoctorResponse(AppSchema):
    id: str
    user_id: str
    department_id: str | None
    specialization: str
    license_number: str
    bio: str | None
    years_of_experience: int
    consultation_fee: int
    is_available: bool
    created_at: datetime

class DoctorWithUser(DoctorResponse):
    user: UserResponse
