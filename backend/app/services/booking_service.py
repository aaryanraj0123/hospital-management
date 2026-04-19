"""
Atomic booking: SELECT FOR UPDATE NOWAIT on Slot row.
Pattern: first writer wins, all concurrent requests get OperationalError → 409.
"""
import structlog
from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import (
    ForbiddenException, InvalidTransitionException,
    NotFoundException, SlotUnavailableException,
)
from app.models.appointment import Appointment, VALID_TRANSITIONS
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.models.payment import Payment
from app.models.slot import Slot, SlotStatus
from app.models.user import User
from app.schemas.appointment import (
    AppointmentCreate, AppointmentDetail,
    AppointmentResponse, AppointmentRescheduleRequest,
)
from app.schemas.common import PaginatedResponse
from app.services.audit_service import AuditService

logger = structlog.get_logger(__name__)


class BookingService:
    def __init__(self, db: AsyncSession, ip: str | None = None) -> None:
        self.db = db
        self.ip = ip
        self.audit = AuditService(db)

    async def book(self, current_user: User, data: AppointmentCreate) -> AppointmentResponse:
        patient = await self._patient_or_raise(current_user.id)
        slot = await self._lock_slot(data.slot_id)

        doc_res = await self.db.execute(select(Doctor).where(Doctor.id == slot.doctor_id))
        doctor = doc_res.scalar_one_or_none()
        if not doctor or not doctor.is_available:
            raise SlotUnavailableException("Doctor not accepting appointments")

        slot.status = SlotStatus.BOOKED.value
        appt = Appointment(
            patient_id=patient.id, doctor_id=slot.doctor_id,
            slot_id=slot.id, notes=data.notes,
        )
        self.db.add(appt)
        await self.db.flush()

        payment = Payment(
            appointment_id=appt.id,
            amount=doctor.consultation_fee / 100,
            method="cash",
        )
        self.db.add(payment)
        await self.db.flush()

        await self.audit.log("book", "appointment", actor_id=current_user.id,
                             entity_id=appt.id, new_value={"slot_id": slot.id}, ip_address=self.ip)
        logger.info("booked", appt=appt.id, patient=patient.id, slot=slot.id)
        return AppointmentResponse.model_validate(appt)

    async def _lock_slot(self, slot_id: str) -> Slot:
        try:
            res = await self.db.execute(
                select(Slot).where(Slot.id == slot_id).with_for_update(nowait=True)
            )
            slot = res.scalar_one_or_none()
        except OperationalError:
            raise SlotUnavailableException("Slot being booked concurrently — retry")
        if not slot:
            raise NotFoundException("Slot not found")
        if slot.status != SlotStatus.AVAILABLE.value:
            raise SlotUnavailableException(f"Slot is {slot.status}")
        return slot

    async def _transition(self, appt_id: str, to_status: str, actor: User, extra: dict | None = None) -> AppointmentResponse:
        try:
            res = await self.db.execute(
                select(Appointment).where(Appointment.id == appt_id).with_for_update(nowait=True)
            )
            appt = res.scalar_one_or_none()
        except OperationalError:
            raise SlotUnavailableException("Appointment being modified — retry")
        if not appt:
            raise NotFoundException("Appointment not found")
        allowed = VALID_TRANSITIONS.get(appt.status, set())
        if to_status not in allowed:
            raise InvalidTransitionException(appt.status, to_status)
        old = appt.status
        appt.status = to_status
        for k, v in (extra or {}).items():
            setattr(appt, k, v)
        await self.db.flush()
        await self.audit.log(to_status, "appointment", actor_id=actor.id,
                             entity_id=appt_id, old_value={"status": old},
                             new_value={"status": to_status}, ip_address=self.ip)
        return AppointmentResponse.model_validate(appt)

    async def cancel(self, current_user: User, appt_id: str, reason: str | None) -> AppointmentResponse:
        appt = await self._get(appt_id)
        if current_user.role == "patient":
            pat = await self._patient_or_raise(current_user.id)
            if appt.patient_id != pat.id:
                raise ForbiddenException("Cannot cancel others appointments")
        result = await self._transition(appt_id, "cancelled", actor=current_user,
                                        extra={"cancellation_reason": reason})
        # Free the slot
        s_res = await self.db.execute(select(Slot).where(Slot.id == appt.slot_id))
        slot = s_res.scalar_one_or_none()
        if slot:
            slot.status = SlotStatus.AVAILABLE.value
        return result

    async def confirm(self, current_user: User, appt_id: str) -> AppointmentResponse:
        appt = await self._get(appt_id)
        if current_user.role == "doctor":
            d = (await self.db.execute(select(Doctor).where(Doctor.user_id == current_user.id))).scalar_one_or_none()
            if not d or appt.doctor_id != d.id:
                raise ForbiddenException("Cannot confirm others appointments")
        return await self._transition(appt_id, "confirmed", actor=current_user)

    async def complete(self, current_user: User, appt_id: str) -> AppointmentResponse:
        appt = await self._get(appt_id)
        if current_user.role == "doctor":
            d = (await self.db.execute(select(Doctor).where(Doctor.user_id == current_user.id))).scalar_one_or_none()
            if not d or appt.doctor_id != d.id:
                raise ForbiddenException("Cannot complete others appointments")
        return await self._transition(appt_id, "completed", actor=current_user)

    async def reschedule(self, current_user: User, appt_id: str, data: AppointmentRescheduleRequest) -> AppointmentResponse:
        old_appt = await self._get(appt_id)
        if current_user.role == "patient":
            pat = await self._patient_or_raise(current_user.id)
            if old_appt.patient_id != pat.id:
                raise ForbiddenException("Cannot reschedule others appointments")
        new_slot = await self._lock_slot(data.new_slot_id)
        old_slot_res = await self.db.execute(
            select(Slot).where(Slot.id == old_appt.slot_id).with_for_update(nowait=True)
        )
        old_slot = old_slot_res.scalar_one_or_none()
        if old_slot:
            old_slot.status = SlotStatus.AVAILABLE.value
        allowed = VALID_TRANSITIONS.get(old_appt.status, set())
        if "rescheduled" not in allowed:
            raise InvalidTransitionException(old_appt.status, "rescheduled")
        old_appt.status = "rescheduled"
        await self.db.flush()
        new_slot.status = SlotStatus.BOOKED.value
        new_appt = Appointment(
            patient_id=old_appt.patient_id, doctor_id=new_slot.doctor_id,
            slot_id=new_slot.id, notes=data.reason, rescheduled_from_id=old_appt.id,
        )
        self.db.add(new_appt)
        await self.db.flush()
        await self.audit.log("reschedule", "appointment", actor_id=current_user.id,
                             entity_id=new_appt.id, old_value={"appt_id": appt_id},
                             new_value={"new_appt_id": new_appt.id}, ip_address=self.ip)
        return AppointmentResponse.model_validate(new_appt)

    async def list_appointments(
        self, current_user: User,
        status: str | None = None,
        page: int = 1, page_size: int = 20,
    ) -> PaginatedResponse[AppointmentDetail]:
        q = select(Appointment).options(joinedload(Appointment.slot))
        if current_user.role == "patient":
            pat = await self._patient_or_raise(current_user.id)
            q = q.where(Appointment.patient_id == pat.id)
        elif current_user.role == "doctor":
            d = (await self.db.execute(select(Doctor).where(Doctor.user_id == current_user.id))).scalar_one_or_none()
            if d:
                q = q.where(Appointment.doctor_id == d.id)
        if status:
            q = q.where(Appointment.status == status)
        total = (await self.db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
        q = q.order_by(Appointment.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        items = [AppointmentDetail.model_validate(a) for a in (await self.db.execute(q)).unique().scalars()]
        return PaginatedResponse(items=items, total=total, page=page, page_size=page_size,
                                 pages=(total + page_size - 1) // page_size)

    async def get_detail(self, current_user: User, appt_id: str) -> AppointmentDetail:
        res = await self.db.execute(
            select(Appointment).options(joinedload(Appointment.slot)).where(Appointment.id == appt_id)
        )
        appt = res.unique().scalar_one_or_none()
        if not appt:
            raise NotFoundException("Appointment not found")
        if current_user.role == "patient":
            pat = await self._patient_or_raise(current_user.id)
            if appt.patient_id != pat.id:
                raise ForbiddenException("Access denied")
        elif current_user.role == "doctor":
            d = (await self.db.execute(select(Doctor).where(Doctor.user_id == current_user.id))).scalar_one_or_none()
            if not d or appt.doctor_id != d.id:
                raise ForbiddenException("Access denied")
        return AppointmentDetail.model_validate(appt)

    async def _patient_or_raise(self, user_id: str) -> Patient:
        res = await self.db.execute(select(Patient).where(Patient.user_id == user_id))
        p = res.scalar_one_or_none()
        if not p:
            raise NotFoundException("Patient profile not found")
        return p

    async def _get(self, appt_id: str) -> Appointment:
        res = await self.db.execute(select(Appointment).where(Appointment.id == appt_id))
        a = res.scalar_one_or_none()
        if not a:
            raise NotFoundException("Appointment not found")
        return a
