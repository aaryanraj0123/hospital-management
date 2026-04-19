import structlog
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.core.exceptions import AppException

logger = structlog.get_logger(__name__)


def _err(code: int, err_code: str, msg: str, details: object = None) -> JSONResponse:
    body: dict = {"error": {"code": err_code, "message": msg}}
    if details:
        body["error"]["details"] = details
    return JSONResponse(status_code=code, content=body)


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def app_exc(request: Request, exc: AppException) -> JSONResponse:
        logger.warning("app_error", code=exc.error_code, msg=exc.message)
        return _err(exc.status_code, exc.error_code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_exc(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [{"field": ".".join(str(l) for l in e["loc"]), "message": e["msg"]} for e in exc.errors()]
        return _err(status.HTTP_422_UNPROCESSABLE_ENTITY, "VALIDATION_ERROR", "Validation failed", errors)

    @app.exception_handler(Exception)
    async def unhandled(request: Request, exc: Exception) -> JSONResponse:
        logger.error("unhandled", type=type(exc).__name__, exc=str(exc))
        return _err(500, "INTERNAL_ERROR", "An unexpected error occurred")
