from datetime import date
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser, require_doctor_admin
from app.dependencies.db import get_db
from app.schemas.slot import SlotGenerateRequest, SlotResponse
from app.services.slot_service import SlotService

router = APIRouter(prefix="/slots", tags=["Slots"])

@router.get("/available", response_model=list[SlotResponse])
async def available(db: Annotated[AsyncSession, Depends(get_db)],
                    doctor_id: str = Query(...), date: date = Query(...)):
    return await SlotService(db).get_available(doctor_id, date)

@router.post("/generate", dependencies=[require_doctor_admin])
async def generate(data: SlotGenerateRequest, current_user: CurrentUser,
                   db: Annotated[AsyncSession, Depends(get_db)]) -> dict:
    return await SlotService(db).generate(data.doctor_id, data.from_date, data.to_date, current_user)

@router.patch("/{slot_id}/block", response_model=SlotResponse, dependencies=[require_doctor_admin])
async def block(slot_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await SlotService(db).block(slot_id, current_user)
