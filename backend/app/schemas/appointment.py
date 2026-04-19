from datetime import datetime
from pydantic import Field
from app.schemas.common import AppSchema
from app.schemas.slot import SlotResponse

class AppointmentCreate(AppSchema):
    slot_id: str
    notes: str | None = Field(default=None, max_length=1000)

class AppointmentCancelRequest(AppSchema):
    cancellation_reason: str | None = Field(default=None, max_length=500)

class AppointmentRescheduleRequest(AppSchema):
    new_slot_id: str
    reason: str | None = None

class AppointmentResponse(AppSchema):
    id: str
    patient_id: str
    doctor_id: str
    slot_id: str
    status: str
    notes: str | None
    cancellation_reason: str | None
    rescheduled_from_id: str | None
    created_at: datetime
    updated_at: datetime

class AppointmentDetail(AppointmentResponse):
    slot: SlotResponse
