from typing import Annotated
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser, require_doctor_admin, require_patient, require_patient_admin
from app.dependencies.db import get_db
from app.schemas.appointment import (AppointmentCancelRequest, AppointmentCreate,
    AppointmentDetail, AppointmentResponse, AppointmentRescheduleRequest)
from app.schemas.common import PaginatedResponse
from app.services.booking_service import BookingService

router = APIRouter(prefix="/appointments", tags=["Appointments"])

@router.post("/", response_model=AppointmentResponse, status_code=201, dependencies=[require_patient])
async def book(data: AppointmentCreate, current_user: CurrentUser,
               request: Request, db: Annotated[AsyncSession, Depends(get_db)]):
    return await BookingService(db, ip=request.client.host if request.client else None).book(current_user, data)

@router.get("/", response_model=PaginatedResponse[AppointmentDetail])
async def list_appointments(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)],
                             status: str | None = Query(None), page: int = Query(1, ge=1),
                             page_size: int = Query(20, ge=1, le=100)):
    return await BookingService(db).list_appointments(current_user, status=status, page=page, page_size=page_size)

@router.get("/{appt_id}", response_model=AppointmentDetail)
async def get_appt(appt_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await BookingService(db).get_detail(current_user, appt_id)

@router.patch("/{appt_id}/cancel", response_model=AppointmentResponse, dependencies=[require_patient_admin])
async def cancel(appt_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)],
                 body: AppointmentCancelRequest | None = None):
    return await BookingService(db).cancel(current_user, appt_id, body.cancellation_reason if body else None)

@router.patch("/{appt_id}/confirm", response_model=AppointmentResponse, dependencies=[require_doctor_admin])
async def confirm(appt_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await BookingService(db).confirm(current_user, appt_id)

@router.patch("/{appt_id}/complete", response_model=AppointmentResponse, dependencies=[require_doctor_admin])
async def complete(appt_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await BookingService(db).complete(current_user, appt_id)

@router.patch("/{appt_id}/reschedule", response_model=AppointmentResponse, dependencies=[require_patient_admin])
async def reschedule(appt_id: str, data: AppointmentRescheduleRequest, current_user: CurrentUser,
                     db: Annotated[AsyncSession, Depends(get_db)]):
    return await BookingService(db).reschedule(current_user, appt_id, data)
