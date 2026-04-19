from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.doctor import Doctor
from app.models.schedule import Schedule
from app.models.user import User
from app.schemas.schedule import ScheduleCreate, ScheduleResponse, ScheduleUpdate

class ScheduleService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, user: User, doctor_id: str, data: ScheduleCreate) -> ScheduleResponse:
        await self._check_access(user, doctor_id)
        s = Schedule(doctor_id=doctor_id, day_of_week=data.day_of_week,
                     start_time=data.start_time, end_time=data.end_time,
                     slot_duration_minutes=data.slot_duration_minutes)
        self.db.add(s)
        await self.db.flush()
        return ScheduleResponse.model_validate(s)

    async def list_for_doctor(self, doctor_id: str) -> list[ScheduleResponse]:
        res = await self.db.execute(
            select(Schedule).where(Schedule.doctor_id == doctor_id, Schedule.is_active == True)
            .order_by(Schedule.day_of_week, Schedule.start_time)
        )
        return [ScheduleResponse.model_validate(s) for s in res.scalars()]

    async def update(self, user: User, sched_id: str, data: ScheduleUpdate) -> ScheduleResponse:
        s = await self._get(sched_id)
        await self._check_access(user, s.doctor_id)
        for k, v in data.model_dump(exclude_none=True).items():
            setattr(s, k, v)
        await self.db.flush()
        return ScheduleResponse.model_validate(s)

    async def delete(self, user: User, sched_id: str) -> None:
        s = await self._get(sched_id)
        await self._check_access(user, s.doctor_id)
        s.is_active = False
        await self.db.flush()

    async def _check_access(self, user: User, doctor_id: str) -> None:
        if user.role == "admin": return
        res = await self.db.execute(select(Doctor).where(Doctor.user_id == user.id))
        d = res.scalar_one_or_none()
        if not d or d.id != doctor_id:
            raise ForbiddenException("Can only manage own schedules")

    async def _get(self, sched_id: str) -> Schedule:
        res = await self.db.execute(select(Schedule).where(Schedule.id == sched_id))
        s = res.scalar_one_or_none()
        if not s: raise NotFoundException("Schedule not found")
        return s
