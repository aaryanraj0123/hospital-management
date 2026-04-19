import enum, uuid
from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class PaymentMethod(str, enum.Enum):
    CASH = "cash"
    CARD = "card"
    UPI = "upi"
    INSURANCE = "insurance"

class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    appointment_id: Mapped[str] = mapped_column(String(36), ForeignKey("appointments.id", ondelete="CASCADE"), unique=True, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=PaymentStatus.PENDING.value)
    method: Mapped[str] = mapped_column(String(20), nullable=False, default=PaymentMethod.CASH.value)
    transaction_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    gateway_response: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    completed_at = mapped_column(DateTime(timezone=True), nullable=True)
    refunded_at = mapped_column(DateTime(timezone=True), nullable=True)
    appointment: Mapped["Appointment"] = relationship("Appointment", back_populates="payment", lazy="noload")
    __table_args__ = (Index("ix_payments_appt", "appointment_id"),)
