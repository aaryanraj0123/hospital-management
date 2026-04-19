import enum, uuid
from sqlalchemy import Date, ForeignKey, Index, Integer, String, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class SlotStatus(str, enum.Enum):
    AVAILABLE = "available"
    BOOKED = "booked"
    BLOCKED = "blocked"

class Slot(Base):
    __tablename__ = "slots"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    doctor_id: Mapped[str] = mapped_column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    slot_date = mapped_column(Date, nullable=False)
    start_time = mapped_column(Time, nullable=False)
    end_time = mapped_column(Time, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=SlotStatus.AVAILABLE.value)
    doctor: Mapped["Doctor"] = relationship("Doctor", back_populates="slots", lazy="noload")
    appointment: Mapped["Appointment | None"] = relationship("Appointment", back_populates="slot", uselist=False, lazy="noload")
    __table_args__ = (
        UniqueConstraint("doctor_id", "slot_date", "start_time", name="uq_slot_doctor_date_time"),
        Index("ix_slots_doc_date", "doctor_id", "slot_date"),
        Index("ix_slots_status", "status"),
    )
