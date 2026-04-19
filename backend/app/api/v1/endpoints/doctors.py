from typing import Annotated
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser, require_doctor_admin
from app.dependencies.db import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.doctor import DoctorResponse, DoctorUpdate, DoctorWithUser
from app.services.doctor_service import DoctorService

router = APIRouter(prefix="/doctors", tags=["Doctors"])

@router.get("/", response_model=PaginatedResponse[DoctorWithUser])
async def search(db: Annotated[AsyncSession, Depends(get_db)],
                 q: str | None = Query(None), specialization: str | None = Query(None),
                 is_available: bool | None = Query(None),
                 page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    return await DoctorService(db).search(q=q, specialization=specialization,
                                          is_available=is_available, page=page, page_size=page_size)

@router.get("/{doctor_id}", response_model=DoctorWithUser)
async def get_doctor(doctor_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await DoctorService(db).get(doctor_id)

@router.put("/{doctor_id}", response_model=DoctorResponse, dependencies=[require_doctor_admin])
async def update_doctor(doctor_id: str, data: DoctorUpdate, current_user: CurrentUser,
                         db: Annotated[AsyncSession, Depends(get_db)]):
    return await DoctorService(db).update(current_user, doctor_id, data)
