from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_root_and_health(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "API Running"}

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"success": True, "status": "ok"}


def test_cors_preflight(client):
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert response.headers["access-control-allow-credentials"] == "true"


def test_health_returns_503_when_database_is_unreachable(tmp_path):
    settings = Settings(
        _env_file=None,
        env="development",
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'missing' / 'nope.db'}",
        jwt_secret="test-secret-key-that-is-long-enough-for-hs256",
        auto_create_tables=False,
    )
    app = create_app(settings)

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "success": False,
        "status": "error",
        "message": "Database unavailable",
    }
