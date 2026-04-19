from datetime import datetime
from pydantic import Field
from app.schemas.common import AppSchema

class DepartmentCreate(AppSchema):
    name: str = Field(min_length=2, max_length=200)
    description: str | None = None

class DepartmentUpdate(AppSchema):
    name: str | None = None
    description: str | None = None
    head_doctor_id: str | None = None

class DepartmentResponse(AppSchema):
    id: str
    name: str
    description: str | None
    head_doctor_id: str | None
    created_at: datetime
