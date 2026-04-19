import structlog, logging
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import api_router
from app.api.v1.endpoints.health import router as health_router
from app.core.config import settings
from app.core.database import close_engine, get_engine
from app.core.error_handlers import register_handlers
from app.core.middleware import RequestLoggingMiddleware

def _setup_logging():
    level = logging.DEBUG if settings.debug else logging.INFO
    json_logs = settings.app_env not in ("development", "test")
    shared = [structlog.contextvars.merge_contextvars, structlog.stdlib.add_log_level, structlog.processors.TimeStamper(fmt="iso", utc=True)]
    renderer = structlog.processors.JSONRenderer() if json_logs else structlog.dev.ConsoleRenderer(colors=True)
    structlog.configure(processors=[*shared, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
                        logger_factory=structlog.stdlib.LoggerFactory(),
                        wrapper_class=structlog.stdlib.BoundLogger, cache_logger_on_first_use=True)
    formatter = structlog.stdlib.ProcessorFormatter(foreign_pre_chain=shared,
                    processors=[structlog.stdlib.ProcessorFormatter.remove_processors_meta, renderer])
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

logger = structlog.get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    _setup_logging()
    logger.info("startup", app=settings.app_name, version=settings.app_version, env=settings.app_env)
    try:
        from sqlalchemy import text
        async with get_engine().connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("db_ok")
    except Exception as e:
        logger.error("db_failed", error=str(e))
        raise
    yield
    logger.info("shutdown")
    await close_engine()

def create_app() -> FastAPI:
    docs = settings.docs_url if settings.app_env != "production" else None
    app = FastAPI(title=settings.app_name, version=settings.app_version, docs_url=docs,
                  redoc_url="/redoc" if docs else None, openapi_url="/openapi.json" if docs else None,
                  lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins,
                       allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
    app.add_middleware(RequestLoggingMiddleware)
    register_handlers(app)
    app.include_router(health_router)
    app.include_router(api_router)
    return app

app = create_app()
