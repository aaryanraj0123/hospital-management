import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.doctor import Doctor
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.doctor import DoctorUpdate, DoctorWithUser, DoctorResponse

logger = structlog.get_logger(__name__)


class DoctorService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def search(
        self,
        q: str | None = None,
        specialization: str | None = None,
        is_available: bool | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> PaginatedResponse[DoctorWithUser]:
        """
        FIX 1: Separate count query (no joinedload) from data query (with joinedload).
        joinedload in a subquery causes COUNT to return wrong results or zero.

        FIX 2: Count query uses a plain select(Doctor) with only WHERE clauses —
        no joins — so COUNT is accurate.

        FIX 3: Bio search uses OR only when bio column is non-null to prevent
        crashing when bio is NULL and ilike is applied.
        """
        # ── Build WHERE conditions separately (shared by count + data queries) ──
        conditions = []

        if is_available is not None:
            conditions.append(Doctor.is_available == is_available)

        if specialization:
            conditions.append(Doctor.specialization.ilike(f"%{specialization}%"))

        if q:
            # Safe OR: ilike on nullable bio only if not null, else only search specialization
            from sqlalchemy import or_, and_
            conditions.append(
                or_(
                    Doctor.specialization.ilike(f"%{q}%"),
                    and_(Doctor.bio.isnot(None), Doctor.bio.ilike(f"%{q}%")),
                )
            )

        # ── COUNT query: no joinedload, plain Doctor table ───────────────────
        count_query = select(func.count(Doctor.id))
        for cond in conditions:
            count_query = count_query.where(cond)

        total = (await self.db.execute(count_query)).scalar_one()

        # ── DATA query: with joinedload for user relationship ─────────────────
        data_query = select(Doctor).options(joinedload(Doctor.user))
        for cond in conditions:
            data_query = data_query.where(cond)

        data_query = data_query.order_by(Doctor.years_of_experience.desc())
        data_query = data_query.offset((page - 1) * page_size).limit(page_size)

        result = await self.db.execute(data_query)
        doctors = result.unique().scalars().all()

        # FIX 4: Validate each doctor individually — skip broken records instead
        # of crashing the entire response with a list comprehension exception.
        items = []
        for d in doctors:
            try:
                items.append(DoctorWithUser.model_validate(d))
            except Exception as e:
                logger.warning("doctor_validate_failed", doctor_id=d.id, error=str(e))

        pages = max(1, (total + page_size - 1) // page_size)
        return PaginatedResponse(
            items=items, total=total, page=page, page_size=page_size, pages=pages
        )

    async def get(self, doctor_id: str) -> DoctorWithUser:
        res = await self.db.execute(
            select(Doctor).options(joinedload(Doctor.user)).where(Doctor.id == doctor_id)
        )
        d = res.unique().scalar_one_or_none()
        if not d:
            raise NotFoundException("Doctor not found")
        return DoctorWithUser.model_validate(d)

    async def update(self, current_user: User, doctor_id: str, data: DoctorUpdate) -> DoctorResponse:
        res = await self.db.execute(select(Doctor).where(Doctor.id == doctor_id))
        d = res.scalar_one_or_none()
        if not d:
            raise NotFoundException("Doctor not found")
        if current_user.role != "admin" and d.user_id != current_user.id:
            raise ForbiddenException("Can only update own profile")
        for k, v in data.model_dump(exclude_none=True).items():
            setattr(d, k, v)
        await self.db.flush()
        return DoctorResponse.model_validate(d)
