from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    app_name: str = "WEBNEXA API"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+asyncpg://webnexa:change-me@localhost:5432/webnexa"
    db_host: str = ""
    db_port: int = Field(default=5432, ge=1, le=65535)
    postgres_db: str = ""
    postgres_user: str = ""
    database_password: str = ""
    cors_origins: str = "http://localhost:3000"
    log_level: str = "INFO"
    jwt_secret_key: str = ""
    jwt_access_token_minutes: int = Field(default=30, ge=5, le=1440)
    jwt_issuer: str = Field(default="webnexa-api", min_length=1, max_length=200)
    jwt_audience: str = Field(default="webnexa-clients", min_length=1, max_length=200)
    login_throttle_hmac_secret: str = ""
    smtp_host: str = ""
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str = ""
    smtp_password: str = ""
    verification_token_encryption_key: str = ""
    smtp_starttls: bool = True
    email_from: str = ""
    telegram_bot_token: str = ""
    telegram_bot_username: str = ""
    telegram_webhook_secret: str = ""
    notification_verification_minutes: int = Field(default=15, ge=1, le=1440)
    notification_worker_poll_seconds: float = Field(default=3.0, gt=0, le=300)
    notification_worker_batch_size: int = Field(default=25, ge=1, le=500)
    project_event_worker_poll_seconds: float = Field(default=3.0, gt=0, le=300)
    project_event_worker_batch_size: int = Field(default=25, ge=1, le=500)
    verification_email_worker_poll_seconds: float = Field(default=3.0, gt=0, le=300)
    verification_email_worker_batch_size: int = Field(default=20, ge=1, le=500)
    project_event_outbox_enabled: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        secrets_dir="/run/secrets",
        extra="ignore",
    )

    @property
    def resolved_database_url(self) -> str:
        if self.db_host and self.postgres_db and self.postgres_user and self.database_password:
            return URL.create(
                "postgresql+asyncpg",
                username=self.postgres_user,
                password=self.database_password,
                host=self.db_host,
                port=self.db_port,
                database=self.postgres_db,
            ).render_as_string(hide_password=False)
        return self.database_url

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
