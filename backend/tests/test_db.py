import ssl

import pytest
from pydantic import ValidationError

from app.core.config import BACKEND_ROOT, Settings
from app.core.db import (
    build_engine_kwargs,
    build_ssl_context,
    ca_file,
    normalize_database_url,
    requires_ssl,
    resolve_database_url,
    strip_sslmode,
)

BASE_ENV = {"_env_file": None, "env": "development"}


def make_settings(**overrides) -> Settings:
    values = {**BASE_ENV, **overrides}
    return Settings(**values)


def test_plain_postgres_urls_are_converted_for_asyncpg():
    assert (
        normalize_database_url("postgresql://user:pass@localhost:5432/db")
        == "postgresql+asyncpg://user:pass@localhost:5432/db"
    )
    assert (
        normalize_database_url("postgres://user:pass@localhost:5432/db")
        == "postgresql+asyncpg://user:pass@localhost:5432/db"
    )


def test_async_and_sqlite_urls_are_unchanged():
    async_url = "postgresql+asyncpg://user:pass@localhost:5432/db"
    sqlite_url = "sqlite+aiosqlite:///test.db"
    assert normalize_database_url(async_url) == async_url
    assert normalize_database_url(sqlite_url) == sqlite_url


def test_database_url_takes_precedence_over_discrete_db_vars():
    settings = make_settings(
        database_url="postgres://u:p@aiven.example:12345/defaultdb",
        db_host="ignored.example",
        db_user="ignored",
        db_password="ignored",
        db_name="ignored",
    )
    assert resolve_database_url(settings) == "postgresql+asyncpg://u:p@aiven.example:12345/defaultdb"


def test_discrete_db_vars_are_assembled_with_encoded_credentials():
    settings = make_settings(
        db_host="aiven.example",
        db_port=12345,
        db_user="avnadmin",
        db_password="p@ss/w:rd word",
        db_name="defaultdb",
    )
    assert (
        resolve_database_url(settings)
        == "postgresql+asyncpg://avnadmin:p%40ss%2Fw%3Ard%20word@aiven.example:12345/defaultdb"
    )


def test_missing_database_configuration_raises():
    with pytest.raises(RuntimeError, match="Database is not configured"):
        resolve_database_url(make_settings())


def test_sslmode_is_stripped_from_url_and_returned():
    cleaned, sslmode = strip_sslmode(
        "postgresql+asyncpg://u:p@aiven.example:12345/defaultdb?sslmode=require&application_name=api"
    )
    assert sslmode == "require"
    assert "sslmode" not in cleaned
    assert "application_name=api" in cleaned

    unchanged, missing = strip_sslmode("postgresql+asyncpg://u:p@aiven.example:12345/defaultdb")
    assert unchanged.endswith("/defaultdb")
    assert missing is None


def test_ssl_auto_enabled_for_remote_hosts_only():
    remote = "postgresql+asyncpg://u:p@aiven.example:12345/defaultdb"
    local = "postgresql+asyncpg://u:p@localhost:5432/db"
    sqlite = "sqlite+aiosqlite:///test.db"

    settings = make_settings()
    assert requires_ssl(settings, remote, None) is True
    assert requires_ssl(settings, local, None) is False
    assert requires_ssl(settings, sqlite, None) is False

    assert requires_ssl(make_settings(db_ssl=False), remote, None) is False
    assert requires_ssl(settings, remote, "disable") is False
    assert requires_ssl(make_settings(db_ssl=False), remote, "require") is True


def test_ssl_context_loads_bundled_aiven_ca():
    assert ca_file(make_settings()) == BACKEND_ROOT / "certs" / "ca.pem"
    context = build_ssl_context(make_settings())
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname is True


def test_missing_ca_file_fails_fast(tmp_path):
    settings = make_settings(db_ca_path=str(tmp_path / "missing-ca.pem"))
    with pytest.raises(RuntimeError, match="CA bundle not found"):
        build_ssl_context(settings)


def test_engine_kwargs_for_remote_postgres_include_ssl_and_pool():
    settings = make_settings(db_pool_size=7, db_max_overflow=3)
    url = "postgresql+asyncpg://u:p@aiven.example:12345/defaultdb"
    kwargs = build_engine_kwargs(settings, url, None)

    assert isinstance(kwargs["connect_args"]["ssl"], ssl.SSLContext)
    assert kwargs["pool_size"] == 7
    assert kwargs["max_overflow"] == 3
    assert kwargs["pool_recycle"] == 1800
    assert kwargs["pool_pre_ping"] is True


def test_engine_kwargs_for_sqlite_skip_ssl_and_pool_options():
    settings = make_settings()
    url = "sqlite+aiosqlite:///test.db"
    kwargs = build_engine_kwargs(settings, url, None)

    assert kwargs["connect_args"] == {"check_same_thread": False}
    assert "pool_size" not in kwargs


def test_production_requires_a_strong_jwt_secret():
    with pytest.raises(ValidationError, match="JWT_SECRET"):
        make_settings(env="production", jwt_secret="change-me-in-production")

    settings = make_settings(
        env="production",
        jwt_secret="a-long-random-production-secret-value",
        db_host="aiven.example",
        db_user="avnadmin",
        db_password="secret",
        db_name="defaultdb",
        database_url="postgresql://avnadmin:secret@aiven.example:12345/defaultdb",
    )
    assert settings.is_production is True
