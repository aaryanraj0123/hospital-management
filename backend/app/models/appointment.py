import enum, uuid
from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class AppointmentStatus(str, enum.Enum):
    BOOKED = "booked"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"

VALID_TRANSITIONS: dict[str, set[str]] = {
    "booked": {"confirmed", "cancelled", "rescheduled"},
    "confirmed": {"completed", "cancelled", "rescheduled"},
    "completed": set(),
    "cancelled": set(),
    "rescheduled": set(),
}

class Appointment(Base):
    __tablename__ = "appointments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    doctor_id: Mapped[str] = mapped_column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    slot_id: Mapped[str] = mapped_column(String(36), ForeignKey("slots.id", ondelete="RESTRICT"), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=AppointmentStatus.BOOKED.value)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    cancellation_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    rescheduled_from_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("appointments.id", ondelete="SET NULL"), nullable=True)
    patient: Mapped["Patient"] = relationship("Patient", back_populates="appointments", lazy="noload")
    doctor: Mapped["Doctor"] = relationship("Doctor", back_populates="appointments", lazy="noload")
    slot: Mapped["Slot"] = relationship("Slot", back_populates="appointment", lazy="noload")
    payment: Mapped["Payment | None"] = relationship("Payment", back_populates="appointment", uselist=False, lazy="noload")
    __table_args__ = (Index("ix_appts_patient", "patient_id"), Index("ix_appts_doctor", "doctor_id"), Index("ix_appts_status", "status"))
