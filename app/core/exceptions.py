from typing import Any


class AppError(Exception):
    """Базовая ошибка приложения. Хендлер маппит её в envelope по http_status."""

    code: str = "APP_ERROR"
    http_status: int = 500

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class NotFoundError(AppError):
    code = "NOT_FOUND"
    http_status = 404

    def __init__(self, resource: str, resource_id: object | None = None) -> None:
        # Общая ошибка «не найдено» на все модули: use_case бросает её напрямую,
        # `resource` уходит в details. Заводить ItemNotFoundError/AccountNotFoundError
        # НЕ нужно — специфичный подкласс оправдан только для доменных ошибок
        # (см. InsufficientFundsError), а не для генерик-«не найдено».
        details: dict[str, Any] = {"resource": resource}
        if resource_id is not None:
            details["id"] = str(resource_id)
        super().__init__(f"{resource} not found", details)


class ConflictError(AppError):
    code = "CONFLICT"
    http_status = 409


class ValidationError(AppError):
    code = "VALIDATION_ERROR"
    http_status = 422


class ForbiddenError(AppError):
    code = "FORBIDDEN"
    http_status = 403


class UnauthorizedError(AppError):
    code = "UNAUTHORIZED"
    http_status = 401
