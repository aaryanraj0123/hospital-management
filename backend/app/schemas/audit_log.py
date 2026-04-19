from datetime import datetime
from app.schemas.common import AppSchema

class AuditLogResponse(AppSchema):
    id: str
    actor_id: str | None
    action: str
    entity_type: str
    entity_id: str | None
    old_value: dict | None
    new_value: dict | None
    ip_address: str | None
    created_at: datetime
