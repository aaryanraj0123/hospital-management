import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import create_access_token, hash_password, needs_rehash, verify_password
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.models.user import User
from app.schemas.auth import TokenWithUser, UserRegister, UserResponse
from app.services.audit_service import AuditService

logger = structlog.get_logger(__name__)

class AuthService:
    def __init__(self, db: AsyncSession, ip: str | None = None, ua: str | None = None) -> None:
        self.db = db
        self.ip = ip
        self.ua = ua
        self.audit = AuditService(db)

    async def register(self, data: UserRegister) -> UserResponse:
        exists = (await self.db.execute(select(User).where(User.email == data.email))).scalar_one_or_none()
        if exists:
            raise ConflictException(f"Email already registered")
        user = User(
            email=data.email, hashed_password=hash_password(data.password),
            role=data.role, first_name=data.first_name, last_name=data.last_name,
        )
        self.db.add(user)
        await self.db.flush()
        if user.role == "doctor":
            import uuid
            self.db.add(Doctor(user_id=user.id, specialization="General Practice", license_number=f"TMP-{user.id[:8]}", is_available=True))
        elif user.role == "patient":
            self.db.add(Patient(user_id=user.id))
        await self.db.flush()
        await self.audit.log("register", "user", actor_id=user.id, entity_id=user.id,
            new_value={"email": user.email, "role": user.role}, ip_address=self.ip)
        logger.info("registered", user_id=user.id)
        return UserResponse.model_validate(user)

    async def login(self, email: str, password: str) -> TokenWithUser:
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        dummy = "$argon2id$v=19$m=65536,t=3,p=4$dummy1234567890123456$dummyhash1234567890123456789"
        stored = user.hashed_password if user else dummy
        valid = verify_password(password, stored)
        if not user or not valid or not user.is_active:
            await self.audit.log("login_failed", "user", new_value={"email": email}, ip_address=self.ip)
            raise UnauthorizedException("Invalid credentials")
        if needs_rehash(user.hashed_password):
            user.hashed_password = hash_password(password)
            await self.db.flush()
        token = create_access_token(user.id, {"role": user.role, "email": user.email})
        await self.audit.log("login", "user", actor_id=user.id, entity_id=user.id, ip_address=self.ip)
        logger.info("login", user_id=user.id)
        return TokenWithUser(
            access_token=token,
            expires_in=settings.access_token_expire_minutes * 60,
            user=UserResponse.model_validate(user),
        )
