from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser, require_doctor_admin
from app.dependencies.db import get_db
from app.schemas.common import SuccessResponse
from app.schemas.schedule import ScheduleCreate, ScheduleResponse, ScheduleUpdate
from app.services.schedule_service import ScheduleService

router = APIRouter(prefix="/schedules", tags=["Schedules"])

@router.get("/doctor/{doctor_id}", response_model=list[ScheduleResponse])
async def list_schedules(doctor_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await ScheduleService(db).list_for_doctor(doctor_id)

@router.post("/doctor/{doctor_id}", response_model=ScheduleResponse, status_code=201,
             dependencies=[require_doctor_admin])
async def create_schedule(doctor_id: str, data: ScheduleCreate, current_user: CurrentUser,
                           db: Annotated[AsyncSession, Depends(get_db)]):
    return await ScheduleService(db).create(current_user, doctor_id, data)

@router.patch("/{schedule_id}", response_model=ScheduleResponse, dependencies=[require_doctor_admin])
async def update_schedule(schedule_id: str, data: ScheduleUpdate, current_user: CurrentUser,
                           db: Annotated[AsyncSession, Depends(get_db)]):
    return await ScheduleService(db).update(current_user, schedule_id, data)

@router.delete("/{schedule_id}", response_model=SuccessResponse, dependencies=[require_doctor_admin])
async def delete_schedule(schedule_id: str, current_user: CurrentUser,
                           db: Annotated[AsyncSession, Depends(get_db)]):
    await ScheduleService(db).delete(current_user, schedule_id)
    return SuccessResponse(message="Schedule deactivated")
