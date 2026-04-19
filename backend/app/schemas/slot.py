from datetime import date as date_type
from datetime import datetime, time
from typing import Optional
from pydantic import Field
from app.schemas.common import AppSchema

class SlotGenerateRequest(AppSchema):
    doctor_id: str
    from_date: date_type
    to_date: date_type

class SlotResponse(AppSchema):
    id: str
    doctor_id: str
    slot_date: date_type
    start_time: time
    end_time: time
    duration_minutes: int
    status: str
    created_at: datetime
