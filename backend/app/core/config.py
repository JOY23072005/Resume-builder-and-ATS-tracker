"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CA_PATH = BACKEND_ROOT / "certs" / "ca.pem"

INSECURE_JWT_SECRETS = {
    "",
    "change-me-in-production",
    "change-me-to-a-long-random-string",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    env: str = "development"
    client_url: str = "http://localhost:5173"
    auto_create_tables: bool = False

    # Database
    # Either DATABASE_URL (takes precedence) or the discrete DB_* values used by
    # the original Node backend. Plain postgres:// URLs are normalised for asyncpg.
    database_url: str | None = None
    db_host: str | None = None
    db_port: int = 5432
    db_user: str | None = None
    db_password: str | None = None
    db_name: str | None = None
    # None = auto (TLS for remote hosts), True = always, False = never.
    db_ssl: bool | None = None
    db_ca_path: str = str(DEFAULT_CA_PATH)
    db_pool_size: int = 5
    db_max_overflow: int = 5
    db_pool_timeout: int = 30
    db_pool_recycle: int = 1800

    # Auth
    jwt_secret: str = "change-me-in-production"
    jwt_expires_days: int = 7
    jwt_cookie_name: str = "jwt"
    google_client_id: str | None = None

    # Email (Brevo transactional API)
    brevo_api_key: str | None = None
    brevo_api_url: str = "https://api.brevo.com/v3/smtp/email"
    brevo_validate_sender: bool = True
    email_from: str | None = None
    email_from_name: str = "RAI Resume Builder"

    # AI
    # GEMINI_MODEL accepts a comma-separated list; models are tried in order.
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    # Independent fallback used when every Gemini model fails.
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-120b"
    groq_base_url: str = "https://api.groq.com/openai/v1"
    ai_rate_limit: int = 30
    ai_rate_window_seconds: int = 60

    @property
    def gemini_models(self) -> list[str]:
        models = [model.strip() for model in (self.gemini_model or "").split(",") if model.strip()]
        return models or ["gemini-2.0-flash"]

    # Job matching (public job boards, cached per process)
    jobs_timeout_seconds: float = 8.0
    jobs_cache_seconds: int = 600

    # PDF
    pdf_concurrency: int = 2
    pdf_timeout_ms: int = 15000
    pdf_engine: str = "auto"

    # OTP
    otp_expiry_minutes: int = 10

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"

    @model_validator(mode="after")
    def _require_strong_production_secret(self) -> "Settings":
        if self.is_production and self.jwt_secret.strip() in INSECURE_JWT_SECRETS:
            raise ValueError(
                "JWT_SECRET must be set to a strong random value when ENV=production"
            )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
