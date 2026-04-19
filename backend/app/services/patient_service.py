from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.patient import Patient
from app.models.user import User
from app.schemas.patient import PatientResponse, PatientUpdate

class PatientService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_my_profile(self, user: User) -> PatientResponse:
        return PatientResponse.model_validate(await self._by_user(user.id))

    async def get_by_id(self, current_user: User, patient_id: str) -> PatientResponse:
        if current_user.role != "admin": raise ForbiddenException("Admin only")
        res = await self.db.execute(select(Patient).where(Patient.id == patient_id))
        p = res.scalar_one_or_none()
        if not p: raise NotFoundException("Patient not found")
        return PatientResponse.model_validate(p)

    async def update(self, user: User, data: PatientUpdate) -> PatientResponse:
        p = await self._by_user(user.id)
        for k, v in data.model_dump(exclude_none=True).items():
            setattr(p, k, v)
        await self.db.flush()
        return PatientResponse.model_validate(p)

    async def _by_user(self, user_id: str) -> Patient:
        res = await self.db.execute(select(Patient).where(Patient.user_id == user_id))
        p = res.scalar_one_or_none()
        if not p: raise NotFoundException("Patient profile not found")
        return p
