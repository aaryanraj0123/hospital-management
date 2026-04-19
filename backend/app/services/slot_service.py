from datetime import date, datetime, time, timedelta, timezone
import uuid
import structlog
from sqlalchemy import and_, func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.doctor import Doctor
from app.models.schedule import Schedule
from app.models.slot import Slot, SlotStatus
from app.models.user import User
from app.schemas.slot import SlotResponse

logger = structlog.get_logger(__name__)

class SlotService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def generate(self, doctor_id: str, from_date: date, to_date: date, current_user: User) -> dict:
        doc_res = await self.db.execute(select(Doctor).where(Doctor.id == doctor_id))
        doctor = doc_res.scalar_one_or_none()
        if not doctor:
            raise NotFoundException("Doctor not found")
        if current_user.role == "doctor" and doctor.user_id != current_user.id:
            raise ForbiddenException("Can only generate own slots")

        sched_res = await self.db.execute(
            select(Schedule).where(and_(Schedule.doctor_id == doctor_id, Schedule.is_active == True))
        )
        schedules = list(sched_res.scalars())
        if not schedules:
            return {"generated": 0, "skipped": 0}

        by_day: dict[int, list[Schedule]] = {}
        for s in schedules:
            by_day.setdefault(s.day_of_week, []).append(s)

        rows = []
        cursor = from_date
        while cursor <= to_date:
            dow = (cursor.weekday() + 1) % 7  # 0=Sun..6=Sat, schedules use 0=Mon
            # Align: schedule day_of_week 0=Mon matches Python weekday() 0=Mon
            dow_py = cursor.weekday()
            if dow_py in by_day:
                for sched in by_day[dow_py]:
                    rows.extend(self._expand(doctor_id, cursor, sched))
            cursor += timedelta(days=1)

        if not rows:
            return {"generated": 0, "skipped": 0}

        stmt = pg_insert(Slot).values(rows)
        stmt = stmt.on_conflict_do_nothing(index_elements=["doctor_id", "slot_date", "start_time"])
        result = await self.db.execute(stmt)
        gen = result.rowcount
        return {"generated": gen, "skipped": len(rows) - gen}

    @staticmethod
    def _expand(doctor_id: str, target_date: date, sched: Schedule) -> list[dict]:
        rows = []
        start_dt = datetime.combine(target_date, sched.start_time)
        end_dt = datetime.combine(target_date, sched.end_time)
        delta = timedelta(minutes=sched.slot_duration_minutes)
        now = datetime.now(tz=timezone.utc).replace(tzinfo=None)
        cursor = start_dt
        while cursor + delta <= end_dt:
            slot_end = cursor + delta
            if target_date > date.today() or cursor > now:
                rows.append({
                    "id": str(uuid.uuid4()),
                    "doctor_id": doctor_id,
                    "slot_date": target_date,
                    "start_time": cursor.time(),
                    "end_time": slot_end.time(),
                    "duration_minutes": sched.slot_duration_minutes,
                    "status": SlotStatus.AVAILABLE.value,
                    "created_at": datetime.now(tz=timezone.utc),
                    "updated_at": datetime.now(tz=timezone.utc),
                })
            cursor = slot_end
        return rows

    async def get_available(self, doctor_id: str, target_date: date) -> list[SlotResponse]:
        result = await self.db.execute(
            select(Slot).where(
                and_(Slot.doctor_id == doctor_id, Slot.slot_date == target_date, Slot.status == SlotStatus.AVAILABLE.value)
            ).order_by(Slot.start_time)
        )
        return [SlotResponse.model_validate(s) for s in result.scalars()]

    async def block(self, slot_id: str, current_user: User) -> SlotResponse:
        res = await self.db.execute(select(Slot).where(Slot.id == slot_id))
        slot = res.scalar_one_or_none()
        if not slot:
            raise NotFoundException("Slot not found")
        if current_user.role == "doctor":
            d = (await self.db.execute(select(Doctor).where(Doctor.user_id == current_user.id))).scalar_one_or_none()
            if not d or d.id != slot.doctor_id:
                raise ForbiddenException("Cannot block others slots")
        slot.status = SlotStatus.BLOCKED.value
        await self.db.flush()
        return SlotResponse.model_validate(slot)
