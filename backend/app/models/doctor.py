import uuid
from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Doctor(Base):
    __tablename__ = "doctors"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    department_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    specialization: Mapped[str] = mapped_column(String(200), nullable=False, default="General Practice")
    license_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    years_of_experience: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    consultation_fee: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    user: Mapped["User"] = relationship("User", back_populates="doctor_profile", lazy="noload")
    department: Mapped["Department | None"] = relationship("Department", back_populates="doctors", foreign_keys=[department_id], lazy="noload")
    schedules: Mapped[list["Schedule"]] = relationship("Schedule", back_populates="doctor", lazy="noload")
    slots: Mapped[list["Slot"]] = relationship("Slot", back_populates="doctor", lazy="noload")
    appointments: Mapped[list["Appointment"]] = relationship("Appointment", back_populates="doctor", lazy="noload")
    __table_args__ = (Index("ix_docs_spec", "specialization"), Index("ix_docs_avail", "is_available"))
