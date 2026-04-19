from fastapi import APIRouter
from sqlalchemy import text
from app.core.config import settings
router = APIRouter(tags=["Health"])

@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": settings.app_name, "version": settings.app_version}

@router.get("/version")
async def version() -> dict:
    return {"name": settings.app_name, "version": settings.app_version, "env": settings.app_env}
