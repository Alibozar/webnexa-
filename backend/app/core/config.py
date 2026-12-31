from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "WEBNEXA API"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+asyncpg://webnexa:change-me@localhost:5432/webnexa"
    cors_origins: str = "http://localhost:3000"
    log_level: str = "INFO"
    jwt_secret_key: str = ""
    jwt_access_token_minutes: int = Field(default=30, ge=5, le=1440)
    jwt_issuer: str = Field(default="webnexa-api", min_length=1, max_length=200)
    jwt_audience: str = Field(default="webnexa-clients", min_length=1, max_length=200)
    login_throttle_hmac_secret: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_starttls: bool = True
    email_from: str = ""
    telegram_bot_token: str = ""
    telegram_bot_username: str = ""
    telegram_webhook_secret: str = ""
    notification_verification_minutes: int = 15
    notification_worker_poll_seconds: float = 3.0
    notification_worker_batch_size: int = 25

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
