from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import structlog
from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.config import Settings, get_settings
from app.core.database import dispose_engine, get_sessionmaker
from app.core.error_handler import register_exception_handlers
from app.core.logging import configure_logging

logger = structlog.get_logger(__name__)


def _build_health_router() -> APIRouter:
    router = APIRouter(tags=["health"])

    @router.get("/health")
    async def health() -> dict[str, str]:
        # Liveness: процесс жив. Без обращения к зависимостям.
        return {"status": "ok"}

    @router.get("/ready")
    async def ready() -> JSONResponse:
        # Readiness: готовы ли принимать трафик (доступна ли БД).
        sessionmaker = get_sessionmaker()
        try:
            async with sessionmaker() as session:
                await session.execute(text("SELECT 1"))
        except Exception as exc:  # noqa: BLE001
            logger.warning("readiness_check_failed", error=str(exc))
            return JSONResponse(status_code=503, content={"status": "unavailable"})
        return JSONResponse(status_code=200, content={"status": "ready"})

    return router


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(debug=settings.debug)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        logger.info("app_startup", environment=settings.environment)
        yield
        await dispose_engine()
        logger.info("app_shutdown")

    app = FastAPI(
        title="FastAPI Service Template",
        version="0.1.0",
        debug=settings.debug,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(_build_health_router())
    # Роутеры модулей подключаются здесь:
    #   from app.modules.<feature>.router import router as <feature>_router
    #   app.include_router(<feature>_router, prefix="/api/v1")

    return app


app = create_app()
