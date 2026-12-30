from pydantic import AliasChoices, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://gestao:gestao_dev@localhost:5432/gestao"
    cors_origins: list[str] = ["http://localhost:5173"]
    session_cookie_name: str = "gestao_session"
    csrf_cookie_name: str = "gestao_csrf"
    session_expire_hours: int = 12
    cookie_secure: bool = False
    login_rate_limit_attempts: int = 5
    login_rate_limit_window_seconds: int = 300
    app_env: str = "development"
    app_base_url: str = Field(default="http://localhost:5173", validation_alias=AliasChoices("APP_BASE_URL", "FRONTEND_URL"))
    email_enabled: bool = Field(default=False, validation_alias=AliasChoices("EMAIL_ENABLED", "MAIL_ENABLED"))
    smtp_host: str = Field(default="localhost", validation_alias=AliasChoices("SMTP_HOST", "MAIL_HOST"))
    smtp_port: int = Field(default=1025, validation_alias=AliasChoices("SMTP_PORT", "MAIL_PORT"))
    smtp_username: str | None = Field(default=None, validation_alias=AliasChoices("SMTP_USERNAME", "MAIL_USERNAME"))
    smtp_password: str | None = Field(default=None, validation_alias=AliasChoices("SMTP_PASSWORD", "MAIL_PASSWORD"))
    smtp_use_tls: bool = Field(default=False, validation_alias=AliasChoices("SMTP_USE_TLS", "MAIL_USE_TLS"))
    smtp_use_ssl: bool = Field(default=False, validation_alias=AliasChoices("SMTP_USE_SSL", "MAIL_USE_SSL"))
    email_from: str = Field(default="no-reply@projetogestao.local", validation_alias=AliasChoices("EMAIL_FROM", "MAIL_FROM"))
    email_from_name: str = Field(default="Projeto Gestão", validation_alias=AliasChoices("EMAIL_FROM_NAME", "MAIL_FROM_NAME"))
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"
    google_authorization_endpoint: str = "https://accounts.google.com/o/oauth2/v2/auth"
    google_token_endpoint: str = "https://oauth2.googleapis.com/token"
    google_jwks_uri: str = "https://www.googleapis.com/oauth2/v3/certs"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", populate_by_name=True)

    @model_validator(mode="after")
    def validate_email_settings(self) -> "Settings":
        if self.smtp_use_tls and self.smtp_use_ssl:
            raise ValueError("SMTP_USE_TLS e SMTP_USE_SSL não podem ser usados juntos.")
        if self.app_env.lower() == "production":
            if not self.email_enabled:
                raise ValueError("EMAIL_ENABLED deve ser true em produção.")
            if not self.smtp_host or not self.smtp_username or not self.smtp_password:
                raise ValueError("SMTP_HOST, SMTP_USERNAME e SMTP_PASSWORD são obrigatórios em produção.")
            if not self.smtp_use_tls and not self.smtp_use_ssl:
                raise ValueError("SMTP_USE_TLS ou SMTP_USE_SSL deve estar ativo em produção.")
            if not self.app_base_url.lower().startswith("https://"):
                raise ValueError("APP_BASE_URL deve usar HTTPS em produção.")
            if not self.cookie_secure:
                raise ValueError("COOKIE_SECURE must be true in production.")
            if not self.google_redirect_uri.lower().startswith("https://"):
                raise ValueError("GOOGLE_REDIRECT_URI must use HTTPS in production.")
            if not self.cors_origins or any(origin == "*" or not origin.lower().startswith("https://") for origin in self.cors_origins):
                raise ValueError("CORS_ORIGINS must contain only explicit HTTPS origins in production.")
            if "gestao_dev" in self.database_url or "localhost" in self.database_url or "@db:" in self.database_url:
                raise ValueError("DATABASE_URL development value cannot be used in production.")
        return self


settings = Settings()

