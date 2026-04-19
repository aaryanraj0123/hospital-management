import enum, uuid
from sqlalchemy import Boolean, String, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    PATIENT = "patient"

class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(512), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default=UserRole.PATIENT.value)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    doctor_profile: Mapped["Doctor | None"] = relationship("Doctor", back_populates="user", uselist=False, lazy="noload")
    patient_profile: Mapped["Patient | None"] = relationship("Patient", back_populates="user", uselist=False, lazy="noload")
    audit_logs: Mapped[list["AuditLog"]] = relationship("AuditLog", back_populates="actor", lazy="noload")
    __table_args__ = (Index("ix_users_email", "email", unique=True), Index("ix_users_role", "role"))
    @property
    def full_name(self) -> str: return f"{self.first_name} {self.last_name}"
