"""Async SQLAlchemy engine/session management plus Aiven-aware URL and TLS helpers."""

import ssl
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import BACKEND_ROOT, DEFAULT_CA_PATH, Settings
from app.models.base import Base

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
SSL_MODES_ON = {"require", "verify-ca", "verify-full"}
SSL_MODES_OFF = {"disable"}


def normalize_database_url(url: str) -> str:
    """Accept plain postgres URLs (as used by the Node backend) and use asyncpg."""
    if url.startswith("postgres://"):
        return "postgresql+asyncpg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+asyncpg://" + url[len("postgresql://") :]
    return url


def is_sqlite_url(url: str) -> bool:
    return url.startswith("sqlite")


def resolve_database_url(settings: Settings) -> str:
    """Return the configured URL, or assemble one from the legacy DB_* values.

    A single DATABASE_URL always wins. Credentials are URL-encoded so passwords
    containing @, / or : do not corrupt the URL.
    """
    if settings.database_url:
        url = settings.database_url
    elif settings.db_host:
        user = quote(settings.db_user or "", safe="")
        password = quote(settings.db_password or "", safe="")
        database = quote(settings.db_name or "", safe="")
        credentials = f"{user}:{password}@" if user else ""
        url = (
            f"postgresql://{credentials}{settings.db_host}:"
            f"{settings.db_port}/{database}"
        )
    else:
        raise RuntimeError(
            "Database is not configured. Set DATABASE_URL or "
            "DB_HOST/DB_PORT/DB_USER/DB_PASSWORD/DB_NAME."
        )

    return normalize_database_url(url)


def strip_sslmode(url: str) -> tuple[str, str | None]:
    """Remove sslmode from the URL (asyncpg rejects it) and return its value."""
    parts = urlsplit(url)
    if not parts.query:
        return url, None

    sslmode: str | None = None
    remaining: list[tuple[str, str]] = []
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        if key.lower() == "sslmode":
            sslmode = value.lower()
        else:
            remaining.append((key, value))

    cleaned = urlunsplit(parts._replace(query=urlencode(remaining)))
    return cleaned, sslmode


def requires_ssl(settings: Settings, url: str, sslmode: str | None) -> bool:
    if is_sqlite_url(url):
        return False
    if sslmode in SSL_MODES_OFF:
        return False
    if sslmode in SSL_MODES_ON:
        return True
    if settings.db_ssl is not None:
        return settings.db_ssl
    host = (urlsplit(url).hostname or "").lower()
    return host not in LOCAL_HOSTS


def ca_file(settings: Settings) -> Path:
    configured = settings.db_ca_path.strip()
    path = Path(configured) if configured else DEFAULT_CA_PATH
    if not path.is_absolute():
        path = BACKEND_ROOT / path
    return path


def build_ssl_context(settings: Settings) -> ssl.SSLContext:
    """Create a verifying TLS context from the Aiven project CA."""
    ca_path = ca_file(settings)
    if not ca_path.is_file():
        raise RuntimeError(
            f"Database CA bundle not found at {ca_path}. Set DB_CA_PATH to the "
            "Aiven CA certificate, or DB_SSL=false for a local Postgres."
        )
    return ssl.create_default_context(cafile=str(ca_path))


def build_engine_kwargs(
    settings: Settings, url: str, sslmode: str | None
) -> dict[str, Any]:
    engine_kwargs: dict[str, Any] = {"echo": False, "pool_pre_ping": True}
    connect_args: dict[str, Any] = {}

    if is_sqlite_url(url):
        connect_args["check_same_thread"] = False
    elif requires_ssl(settings, url, sslmode):
        connect_args["ssl"] = build_ssl_context(settings)

    if connect_args:
        engine_kwargs["connect_args"] = connect_args

    if not is_sqlite_url(url):
        engine_kwargs.update(
            pool_size=max(1, settings.db_pool_size),
            max_overflow=max(0, settings.db_max_overflow),
            pool_timeout=max(1, settings.db_pool_timeout),
            pool_recycle=max(60, settings.db_pool_recycle),
        )

    return engine_kwargs


def resolved_url_and_sslmode(settings: Settings) -> tuple[str, str | None]:
    url = resolve_database_url(settings)
    return strip_sslmode(url)


class Database:
    """Owns the async engine and session factory for one application instance."""

    def __init__(self, settings: Settings) -> None:
        url, sslmode = resolved_url_and_sslmode(settings)
        self.engine: AsyncEngine = create_async_engine(
            url, **build_engine_kwargs(settings, url, sslmode)
        )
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
