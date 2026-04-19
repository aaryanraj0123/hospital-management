import random, uuid
from datetime import datetime, timezone
import structlog
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ForbiddenException, NotFoundException, PaymentException
from app.models.payment import Payment
from app.models.user import User
from app.schemas.payment import PaymentInitiate, PaymentResponse
from app.services.audit_service import AuditService

logger = structlog.get_logger(__name__)

def _now(): return datetime.now(tz=timezone.utc)

class PaymentService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.audit = AuditService(db)

    async def initiate(self, current_user: User, data: PaymentInitiate) -> PaymentResponse:
        from app.models.appointment import Appointment
        from app.models.doctor import Doctor
        appt = (await self.db.execute(select(Appointment).where(Appointment.id == data.appointment_id))).scalar_one_or_none()
        if not appt: raise NotFoundException("Appointment not found")
        existing = (await self.db.execute(select(Payment).where(Payment.appointment_id == data.appointment_id))).scalar_one_or_none()
        if existing: return PaymentResponse.model_validate(existing)
        doc = (await self.db.execute(select(Doctor).where(Doctor.id == appt.doctor_id))).scalar_one_or_none()
        amount = (doc.consultation_fee / 100) if doc else 0.0
        payment = Payment(appointment_id=data.appointment_id, amount=amount, method=data.method)
        self.db.add(payment)
        await self.db.flush()
        await self.audit.log("payment_initiate", "payment", actor_id=current_user.id, entity_id=payment.id, new_value={"amount": amount})
        return PaymentResponse.model_validate(payment)

    async def process(self, current_user: User, payment_id: str) -> PaymentResponse:
        try:
            payment = (await self.db.execute(select(Payment).where(Payment.id == payment_id).with_for_update(nowait=True))).scalar_one_or_none()
        except OperationalError:
            raise PaymentException("Payment being processed concurrently")
        if not payment: raise NotFoundException("Payment not found")
        if payment.status != "pending": raise PaymentException(f"Cannot process payment in state '{payment.status}'")
        gw = self._mock_gateway(float(payment.amount), payment.method)
        payment.status = "completed" if gw["success"] else "failed"
        payment.transaction_id = gw.get("transaction_id")
        payment.gateway_response = gw
        if gw["success"]: payment.completed_at = _now()
        await self.db.flush()
        await self.audit.log("payment_complete", "payment", actor_id=current_user.id, entity_id=payment.id, new_value={"status": payment.status})
        return PaymentResponse.model_validate(payment)

    async def refund(self, current_user: User, payment_id: str) -> PaymentResponse:
        if current_user.role != "admin": raise ForbiddenException("Admin only")
        payment = (await self.db.execute(select(Payment).where(Payment.id == payment_id).with_for_update(nowait=True))).scalar_one_or_none()
        if not payment: raise NotFoundException("Payment not found")
        if payment.status != "completed": raise PaymentException(f"Cannot refund status '{payment.status}'")
        payment.status = "refunded"
        payment.refunded_at = _now()
        payment.gateway_response = {**(payment.gateway_response or {}), "refund_id": f"rfnd_{uuid.uuid4().hex[:12]}"}
        await self.db.flush()
        await self.audit.log("refund", "payment", actor_id=current_user.id, entity_id=payment.id)
        return PaymentResponse.model_validate(payment)

    @staticmethod
    def _mock_gateway(amount: float, method: str) -> dict:
        success = random.random() < 0.85
        r: dict = {"success": success, "gateway": "mock_v1", "amount": amount, "method": method, "ts": _now().isoformat()}
        if success: r["transaction_id"] = f"txn_{uuid.uuid4().hex[:16]}"
        else: r["error"] = "Gateway declined"
        return r
