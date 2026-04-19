from typing import Annotated
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser, require_admin
from app.dependencies.db import get_db
from app.models.appointment import Appointment
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.models.user import User
from app.schemas.auth import UserResponse
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.core.exceptions import ForbiddenException, NotFoundException

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[require_admin])

@router.get("/users", response_model=PaginatedResponse[UserResponse])
async def list_users(db: Annotated[AsyncSession, Depends(get_db)],
                     role: str | None = Query(None), is_active: bool | None = Query(None),
                     page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    q = select(User)
    if role: q = q.where(User.role == role)
    if is_active is not None: q = q.where(User.is_active == is_active)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    res = await db.execute(q.order_by(User.created_at.desc()).offset((page-1)*page_size).limit(page_size))
    items = [UserResponse.model_validate(u) for u in res.scalars()]
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size,
                              pages=(total + page_size - 1) // page_size)

@router.patch("/users/{user_id}/deactivate", response_model=SuccessResponse)
async def deactivate_user(user_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    if user_id == current_user.id: raise ForbiddenException("Cannot deactivate own account")
    res = await db.execute(select(User).where(User.id == user_id))
    u = res.scalar_one_or_none()
    if not u: raise NotFoundException("User not found")
    u.is_active = False
    return SuccessResponse(message="User deactivated")

@router.get("/stats")
async def stats(db: Annotated[AsyncSession, Depends(get_db)]) -> dict:
    async def count(model, *conds):
        q = select(func.count()).select_from(model)
        for c in conds: q = q.where(c)
        return (await db.execute(q)).scalar_one()
    return {
        "total_users": await count(User),
        "total_doctors": await count(Doctor),
        "total_patients": await count(Patient),
        "total_appointments": await count(Appointment),
        "active_doctors": await count(Doctor, Doctor.is_available == True),
        "booked_appointments": await count(Appointment, Appointment.status == "booked"),
        "confirmed_appointments": await count(Appointment, Appointment.status == "confirmed"),
        "completed_appointments": await count(Appointment, Appointment.status == "completed"),
    }
