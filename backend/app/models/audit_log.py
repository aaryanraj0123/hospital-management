import enum, uuid
from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class AuditAction(str, enum.Enum):
    REGISTER = "register"; LOGIN = "login"; LOGIN_FAILED = "login_failed"
    BOOK = "book"; CANCEL = "cancel"; CONFIRM = "confirm"; COMPLETE = "complete"
    RESCHEDULE = "reschedule"; PAYMENT_INITIATE = "payment_initiate"
    PAYMENT_COMPLETE = "payment_complete"; REFUND = "refund"
    SLOT_GENERATE = "slot_generate"; USER_DEACTIVATE = "user_deactivate"

class AuditEntity(str, enum.Enum):
    USER = "user"; APPOINTMENT = "appointment"; SLOT = "slot"
    PAYMENT = "payment"; DOCTOR = "doctor"; PATIENT = "patient"

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    actor_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action: Mapped[str] = mapped_column(String(40), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(30), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    old_value: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    new_value: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    actor: Mapped["User | None"] = relationship("User", back_populates="audit_logs", lazy="noload")
    __table_args__ = (Index("ix_audit_actor", "actor_id"), Index("ix_audit_entity", "entity_type", "entity_id"), Index("ix_audit_created", "created_at"))
