"""Async SQLAlchemy engine/session management."""

from collections.abc import AsyncIterator
from typing import Any

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import Settings
from app.models.base import Base


def normalize_database_url(url: str) -> str:
    """Accept plain postgres:// URLs (as used by the Node backend) and use asyncpg."""
    if url.startswith("postgres://"):
        return "postgresql+asyncpg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+asyncpg://" + url[len("postgresql://") :]
    return url


class Database:
    """Owns the async engine and session factory for one application instance."""

    def __init__(self, settings: Settings) -> None:
        database_url = normalize_database_url(settings.database_url)
        engine_kwargs: dict[str, Any] = {"echo": False, "pool_pre_ping": True}
        connect_args: dict[str, Any] = {}

        if database_url.startswith("sqlite"):
            connect_args["check_same_thread"] = False
        elif settings.db_ssl:
            connect_args["ssl"] = settings.db_ca_path or "require"

        if connect_args:
            engine_kwargs["connect_args"] = connect_args

        self.engine: AsyncEngine = create_async_engine(database_url, **engine_kwargs)
        self.session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            self.engine, expire_on_commit=False
        )

    async def create_all(self) -> None:
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def dispose(self) -> None:
        await self.engine.dispose()

    async def session(self) -> AsyncIterator[AsyncSession]:
        async with self.session_factory() as session:
            yield session
