from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import require_admin
from app.dependencies.db import get_db
from app.models.department import Department
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.schemas.department import DepartmentCreate, DepartmentResponse, DepartmentUpdate
from app.core.exceptions import ConflictException, NotFoundException

router = APIRouter(prefix="/departments", tags=["Departments"])

@router.get("/", response_model=PaginatedResponse[DepartmentResponse])
async def list_depts(db: Annotated[AsyncSession, Depends(get_db)],
                      page: int = 1, page_size: int = 50):
    q = select(Department)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    res = await db.execute(q.offset((page-1)*page_size).limit(page_size).order_by(Department.name))
    items = [DepartmentResponse.model_validate(d) for d in res.scalars()]
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size,
                              pages=(total + page_size - 1) // page_size)

@router.post("/", response_model=DepartmentResponse, status_code=201, dependencies=[require_admin])
async def create_dept(data: DepartmentCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    exists = (await db.execute(select(Department).where(Department.name == data.name))).scalar_one_or_none()
    if exists: raise ConflictException(f"Department '{data.name}' already exists")
    d = Department(**data.model_dump())
    db.add(d)
    await db.flush()
    return DepartmentResponse.model_validate(d)

@router.patch("/{dept_id}", response_model=DepartmentResponse, dependencies=[require_admin])
async def update_dept(dept_id: str, data: DepartmentUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    res = await db.execute(select(Department).where(Department.id == dept_id))
    d = res.scalar_one_or_none()
    if not d: raise NotFoundException("Department not found")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(d, k, v)
    await db.flush()
    return DepartmentResponse.model_validate(d)
