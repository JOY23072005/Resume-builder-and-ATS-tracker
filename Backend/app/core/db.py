"""Async SQLAlchemy engine/session management."""

from collections.abc import AsyncIterator
from typing import Any

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import Settings
from app.models.base import Base


class Database:
    """Owns the async engine and session factory for one application instance."""

    def __init__(self, settings: Settings) -> None:
        engine_kwargs: dict[str, Any] = {"echo": False, "pool_pre_ping": True}
        connect_args: dict[str, Any] = {}

        if settings.database_url.startswith("sqlite"):
            connect_args["check_same_thread"] = False
        elif settings.db_ssl:
            connect_args["ssl"] = "require"
            if settings.db_ca_path:
                connect_args["ssl"] = settings.db_ca_path

        if connect_args:
            engine_kwargs["connect_args"] = connect_args

        self.engine: AsyncEngine = create_async_engine(settings.database_url, **engine_kwargs)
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
