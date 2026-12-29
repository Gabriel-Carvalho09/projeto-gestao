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
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

