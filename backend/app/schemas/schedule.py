from datetime import datetime, time
from pydantic import Field, model_validator
from app.schemas.common import AppSchema

class ScheduleCreate(AppSchema):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    slot_duration_minutes: int = Field(default=30, ge=15, le=120)

    @model_validator(mode="after")
    def end_after_start(self) -> "ScheduleCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self

class ScheduleUpdate(AppSchema):
    start_time: time | None = None
    end_time: time | None = None
    slot_duration_minutes: int | None = Field(default=None, ge=15, le=120)
    is_active: bool | None = None

class ScheduleResponse(AppSchema):
    id: str
    doctor_id: str
    day_of_week: int
    start_time: time
    end_time: time
    slot_duration_minutes: int
    is_active: bool
    created_at: datetime
