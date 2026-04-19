from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser, require_admin, require_patient
from app.dependencies.db import get_db
from app.schemas.patient import PatientResponse, PatientUpdate
from app.services.patient_service import PatientService

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.get("/me", response_model=PatientResponse, dependencies=[require_patient])
async def my_profile(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await PatientService(db).get_my_profile(current_user)

@router.put("/me", response_model=PatientResponse, dependencies=[require_patient])
async def update_profile(data: PatientUpdate, current_user: CurrentUser,
                          db: Annotated[AsyncSession, Depends(get_db)]):
    return await PatientService(db).update(current_user, data)

@router.get("/{patient_id}", response_model=PatientResponse, dependencies=[require_admin])
async def get_patient(patient_id: str, current_user: CurrentUser,
                       db: Annotated[AsyncSession, Depends(get_db)]):
    return await PatientService(db).get_by_id(current_user, patient_id)
