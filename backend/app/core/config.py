"""Application settings loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    env: str = "development"
    client_url: str = "http://localhost:5173"
    auto_create_tables: bool = True

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/resume_builder"
    db_ssl: bool = False
    db_ca_path: str | None = None

    # Auth
    jwt_secret: str = "change-me-in-production"
    jwt_expires_days: int = 7
    jwt_cookie_name: str = "jwt"
    google_client_id: str | None = None

    # Email
    email_user: str | None = None
    email_pass: str | None = None
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 465
    email_from: str | None = None

    # AI
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    ai_rate_limit: int = 30
    ai_rate_window_seconds: int = 60

    # PDF
    pdf_concurrency: int = 2
    pdf_timeout_ms: int = 15000
    pdf_engine: str = "auto"

    # OTP
    otp_expiry_minutes: int = 10

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
