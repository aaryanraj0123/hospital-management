import uuid
from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Department(Base):
    __tablename__ = "departments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    head_doctor_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("doctors.id", ondelete="SET NULL", use_alter=True, name="fk_dept_head_doctor"), nullable=True)
    head_doctor: Mapped["Doctor | None"] = relationship("Doctor", foreign_keys=[head_doctor_id], lazy="noload")
    doctors: Mapped[list["Doctor"]] = relationship("Doctor", back_populates="department", foreign_keys="Doctor.department_id", lazy="noload")
    __table_args__ = (Index("ix_departments_name", "name", unique=True),)
