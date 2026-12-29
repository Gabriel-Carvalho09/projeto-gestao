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
    frontend_url: str = "http://localhost:5173"
    mail_enabled: bool = False
    mail_host: str = "localhost"
    mail_port: int = 1025
    mail_from: str = "no-reply@projetogestao.local"
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

