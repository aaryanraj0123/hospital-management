from datetime import datetime
from app.schemas.common import AppSchema

class PaymentInitiate(AppSchema):
    appointment_id: str
    method: str = "cash"

class PaymentResponse(AppSchema):
    id: str
    appointment_id: str
    amount: float
    status: str
    method: str
    transaction_id: str | None
    gateway_response: dict | None
    completed_at: datetime | None
    refunded_at: datetime | None
    created_at: datetime
