from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
import re


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8",
        case_sensitive=False, extra="ignore",
    )

    app_name: str = "HospitalSystem"
    app_version: str = "2.0.0"
    app_env: str = "development"
    debug: bool = False
    docs_url: str = "/docs"

    secret_key: str = "change-me-in-production-use-secrets-token-hex-32"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Render provides DATABASE_URL as postgres:// — we fix it below
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/hospital_db"
    test_database_url: str = ""

    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_timeout: int = 30

    # CORS — comma-separated list of allowed origins
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def async_database_url(self) -> str:
        """
        Render provides postgres:// — convert to postgresql+asyncpg://
        Also handles postgresql:// → postgresql+asyncpg://
        """
        url = self.database_url
        # Render format
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql+asyncpg://", 1)
        # Standard format without driver
        elif url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        # Already has asyncpg
        elif "asyncpg" not in url and url.startswith("postgresql"):
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return url

    @property
    def allowed_origins(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
