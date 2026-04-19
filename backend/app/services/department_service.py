from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ConflictException, NotFoundException
from app.models.department import Department
from app.schemas.common import PaginatedResponse
from app.schemas.department import DepartmentCreate, DepartmentResponse, DepartmentUpdate

class DepartmentService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, data: DepartmentCreate) -> DepartmentResponse:
        if (await self.db.execute(select(Department).where(Department.name == data.name))).scalar_one_or_none():
            raise ConflictException("Department already exists")
        dept = Department(**data.model_dump())
        self.db.add(dept)
        await self.db.flush()
        return DepartmentResponse.model_validate(dept)

    async def list_all(self, page: int = 1, page_size: int = 50) -> PaginatedResponse[DepartmentResponse]:
        q = select(Department)
        total = (await self.db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
        q = q.order_by(Department.name).offset((page - 1) * page_size).limit(page_size)
        items = [DepartmentResponse.model_validate(d) for d in (await self.db.execute(q)).scalars()]
        return PaginatedResponse(items=items, total=total, page=page, page_size=page_size,
                                 pages=(total + page_size - 1) // page_size)

    async def update(self, dept_id: str, data: DepartmentUpdate) -> DepartmentResponse:
        res = await self.db.execute(select(Department).where(Department.id == dept_id))
        dept = res.scalar_one_or_none()
        if not dept:
            raise NotFoundException("Department not found")
        for k, v in data.model_dump(exclude_none=True).items():
            setattr(dept, k, v)
        await self.db.flush()
        return DepartmentResponse.model_validate(dept)
