from app.core.db import normalize_database_url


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
