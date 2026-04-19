from typing import Annotated
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import require_admin
from app.dependencies.db import get_db
from app.models.audit_log import AuditLog
from app.schemas.audit_log import AuditLogResponse
from app.schemas.common import PaginatedResponse

router = APIRouter(prefix="/audit-logs", tags=["Audit"], dependencies=[require_admin])

@router.get("/", response_model=PaginatedResponse[AuditLogResponse])
async def list_logs(db: Annotated[AsyncSession, Depends(get_db)],
                    action: str | None = Query(None), entity_type: str | None = Query(None),
                    actor_id: str | None = Query(None), entity_id: str | None = Query(None),
                    page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200)):
    q = select(AuditLog)
    if action: q = q.where(AuditLog.action == action)
    if entity_type: q = q.where(AuditLog.entity_type == entity_type)
    if actor_id: q = q.where(AuditLog.actor_id == actor_id)
    if entity_id: q = q.where(AuditLog.entity_id == entity_id)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    q = q.order_by(AuditLog.created_at.desc()).offset((page-1)*page_size).limit(page_size)
    items = [AuditLogResponse.model_validate(l) for l in (await db.execute(q)).scalars()]
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size,
                              pages=(total + page_size - 1) // page_size)
