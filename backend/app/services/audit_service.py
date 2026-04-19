from typing import Any
import structlog
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit_log import AuditLog

logger = structlog.get_logger(__name__)

class AuditService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def log(
        self,
        action: str,
        entity_type: str,
        actor_id: str | None = None,
        entity_id: str | None = None,
        old_value: dict | None = None,
        new_value: dict | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> AuditLog:
        record = AuditLog(
            actor_id=actor_id, action=action, entity_type=entity_type,
            entity_id=entity_id, old_value=old_value, new_value=new_value,
            ip_address=ip_address, user_agent=user_agent,
        )
        self.db.add(record)
        await self.db.flush()
        logger.info("audit", action=action, entity=entity_type, id=entity_id)
        return record
