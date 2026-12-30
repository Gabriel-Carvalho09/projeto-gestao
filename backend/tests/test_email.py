import pytest
from pydantic import ValidationError

from app.auth.email import EmailDeliveryError, send_email
from app.config import Settings, settings


def test_rejeita_tls_e_ssl_ao_mesmo_tempo():
    with pytest.raises(ValidationError, match="SMTP_USE_TLS"):
        Settings(_env_file=None, smtp_use_tls=True, smtp_use_ssl=True)


def test_producao_exige_smtp_tls_credenciais_e_https():
    with pytest.raises(ValidationError, match="EMAIL_ENABLED"):
        Settings(_env_file=None, app_env="production")
    with pytest.raises(ValidationError, match="HTTPS"):
        Settings(_env_file=None, app_env="production", email_enabled=True, smtp_host="smtp.test", smtp_username="u", smtp_password="p", smtp_use_tls=True, app_base_url="http://app.test")


def test_producao_exige_cookie_secure_com_origens_configuradas():
    with pytest.raises(ValidationError, match="COOKIE_SECURE"):
        Settings(
            _env_file=None,
            app_env="production", email_enabled=True, smtp_host="smtp.test", smtp_username="u",
            smtp_password="p", smtp_use_tls=True, app_base_url="https://app.test",
            google_redirect_uri="https://api.test/auth/google/callback",
            cors_origins=["https://app.test"],
            database_url="postgresql+psycopg://user:secret@db.internal:5432/gestao",
        )


def test_envia_smtp_com_starttls_e_autenticacao(monkeypatch):
    calls = []

    class FakeSMTP:
        def __init__(self, host, port, timeout): calls.append(("connect", host, port, timeout))
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def starttls(self): calls.append(("starttls",))
        def login(self, username, password): calls.append(("login", username, password))
        def send_message(self, message): calls.append(("send", message["To"], message["From"], message.get_content()))

    monkeypatch.setattr("app.auth.email.smtplib.SMTP", FakeSMTP)
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "smtp_host", "smtp.test")
    monkeypatch.setattr(settings, "smtp_port", 587)
    monkeypatch.setattr(settings, "smtp_username", "user")
    monkeypatch.setattr(settings, "smtp_password", "password")
    monkeypatch.setattr(settings, "smtp_use_tls", True)
    monkeypatch.setattr(settings, "smtp_use_ssl", False)
    send_email("destino@example.com", "Assunto", "Corpo")
    assert calls[0] == ("connect", "smtp.test", 587, 10)
    assert ("starttls",) in calls
    assert ("login", "user", "password") in calls
    assert any(call[0] == "send" and "destino@example.com" in call for call in calls)


def test_falha_smtp_nao_e_silenciosa(monkeypatch):
    class BrokenSMTP:
        def __init__(self, *args, **kwargs): raise TimeoutError("timeout")

    monkeypatch.setattr("app.auth.email.smtplib.SMTP", BrokenSMTP)
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "smtp_use_tls", False)
    monkeypatch.setattr(settings, "smtp_use_ssl", False)
    with pytest.raises(EmailDeliveryError):
        send_email("destino@example.com", "Assunto", "Corpo")
