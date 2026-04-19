from datetime import date, datetime
from pydantic import Field
from app.schemas.common import AppSchema

class PatientUpdate(AppSchema):
    date_of_birth: date | None = None
    blood_group: str | None = Field(default=None, max_length=5)
    phone: str | None = Field(default=None, max_length=20)
    address: str | None = Field(default=None, max_length=500)
    emergency_contact: str | None = Field(default=None, max_length=20)
    medical_history: dict | None = None

class PatientResponse(AppSchema):
    id: str
    user_id: str
    date_of_birth: date | None
    blood_group: str | None
    phone: str | None
    address: str | None
    emergency_contact: str | None
    medical_history: dict | None
    created_at: datetime
