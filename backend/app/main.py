"""FastAPI application factory."""

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import Settings, get_settings
from app.core.db import Database
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.rate_limit import SlidingWindowRateLimiter

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging()

    database = Database(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.pdf_semaphore = asyncio.Semaphore(max(1, settings.pdf_concurrency))
        app.state.ai_rate_limiter = SlidingWindowRateLimiter(
            settings.ai_rate_limit, settings.ai_rate_window_seconds
        )
        if settings.auto_create_tables:
            await database.create_all()
        yield
        await database.dispose()

    app = FastAPI(
        title="Resume Builder API",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.db = database

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.client_url],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"message": "API Running"}

    @app.get("/health")
    async def health() -> JSONResponse:
        try:
            async with database.engine.connect() as connection:
                await connection.exec_driver_sql("SELECT 1")
        except Exception as exc:
            logger.error("Database health check failed: %s", type(exc).__name__)
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "status": "error",
                    "message": "Database unavailable",
                },
            )
        return JSONResponse(content={"success": True, "status": "ok"})

    from app.api.routes import ai, auth, jobs, resume, user

    app.include_router(auth.router)
    app.include_router(user.router)
    app.include_router(resume.router)
    app.include_router(ai.router)
    app.include_router(jobs.router)

    return app


app = create_app()
