from typing import Annotated
import structlog
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_access_token
from app.dependencies.db import get_db
from app.models.user import User

logger = structlog.get_logger(__name__)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    payload = decode_access_token(token)
    user_id: str | None = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token missing subject")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise UnauthorizedException("User not found")
    if not user.is_active:
        raise UnauthorizedException("Account deactivated")
    structlog.contextvars.bind_contextvars(user_id=user.id, role=user.role)
    return user

async def get_current_active_user(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return current_user

CurrentUser = Annotated[User, Depends(get_current_user)]

def require_role(*roles: str):
    async def _check(user: CurrentUser) -> User:
        if user.role not in roles:
            raise ForbiddenException(f"Role '{user.role}' not permitted")
        return user
    return _check

require_admin = Depends(require_role("admin"))
require_doctor = Depends(require_role("doctor"))
require_patient = Depends(require_role("patient"))
require_doctor_admin = Depends(require_role("doctor", "admin"))
require_patient_admin = Depends(require_role("patient", "admin"))
