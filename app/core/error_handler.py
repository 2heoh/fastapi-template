from typing import Any

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError, ValidationError
from app.core.response import error_response

logger = structlog.get_logger(__name__)

# Поля, значения которых нельзя писать в лог/ответ.
_SENSITIVE_FIELDS = frozenset({"password", "token", "secret", "authorization", "pin", "card_number"})
_REDACTED = "[REDACTED]"


def _redact(errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    redacted: list[dict[str, Any]] = []
    for err in errors:
        item = dict(err)
        loc = item.get("loc", ())
        if any(isinstance(part, str) and part.lower() in _SENSITIVE_FIELDS for part in loc):
            item.pop("input", None)
            item["msg"] = _REDACTED
        redacted.append(item)
    return redacted


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.http_status,
            content=error_response(exc.code, exc.message, exc.details),
        )

    @app.exception_handler(RequestValidationError)
    async def _handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=ValidationError.http_status,
            content=error_response(
                ValidationError.code,
                "Request validation failed",
                {"errors": _redact(list(exc.errors()))},
            ),
        )

    @app.exception_handler(Exception)
    async def _handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        # Трейс пишем в лог, наружу — обезличенное сообщение (без утечки внутренностей).
        logger.exception("unhandled_exception", path=request.url.path, error=str(exc))
        return JSONResponse(
            status_code=500,
            content=error_response("INTERNAL_ERROR", "Internal server error"),
        )
