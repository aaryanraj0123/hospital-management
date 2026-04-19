from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth, doctors, patients, departments,
    schedules, slots, appointments, payments,
    audit_logs, admin, health,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(doctors.router)
api_router.include_router(patients.router)
api_router.include_router(departments.router)
api_router.include_router(schedules.router)
api_router.include_router(slots.router)
api_router.include_router(appointments.router)
api_router.include_router(payments.router)
api_router.include_router(audit_logs.router)
api_router.include_router(admin.router)
