from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./webnexa.db"
    cors_origins: str = "http://localhost:3000"
    lead_rate_limit: int = 8
    lead_rate_window_seconds: int = 60
    admin_login_rate_limit: int = 5
    admin_login_rate_window_seconds: int = 300
    admin_email: str = "admin@webnexa.uz"
    admin_role: str = "super_admin"
    admin_password_hash: str = ""
    admin_token_secret: str = ""
    admin_token_ttl_seconds: int = 1800
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def validate_security_settings(self) -> None:
        if self.app_env.lower() == "production":
            if len(self.admin_token_secret) < 48:
                raise RuntimeError("Production ADMIN_TOKEN_SECRET must contain at least 48 characters.")
            if not self.admin_password_hash.startswith("$argon2id$"):
                raise RuntimeError("Production ADMIN_PASSWORD_HASH must be an Argon2id hash.")
            if "*" in self.cors_origins or not self.allowed_origins:
                raise RuntimeError("Production CORS_ORIGINS must list exact trusted origins.")


settings = Settings()
