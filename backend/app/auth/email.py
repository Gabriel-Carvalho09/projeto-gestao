import smtplib
from email.message import EmailMessage

from app.config import settings


class EmailDeliveryError(RuntimeError):
    """Raised when the configured SMTP server cannot accept a message."""


def confirmation_body(url: str) -> str:
    return f"""Olá!\n\nVocê criou uma conta no Projeto Gestão. Confirme seu e-mail pelo link abaixo:\n\n{url}\n\nEste link é válido por 24 horas e pode ser usado uma única vez.\nSe você não solicitou este cadastro, ignore esta mensagem.\n"""


def recovery_body(url: str) -> str:
    return f"""Olá!\n\nRecebemos uma solicitação para redefinir sua senha do Projeto Gestão. Use o link abaixo:\n\n{url}\n\nEste link é válido por 1 hora e pode ser usado uma única vez.\nSe você não solicitou a recuperação, ignore esta mensagem.\n"""


def send_email(to: str, subject: str, body: str) -> None:
    if not settings.email_enabled:
        return
    message = EmailMessage()
    message["From"] = f"{settings.email_from_name} <{settings.email_from}>"
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    try:
        smtp_class = smtplib.SMTP_SSL if settings.smtp_use_ssl else smtplib.SMTP
        with smtp_class(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
            if settings.smtp_use_tls:
                smtp.starttls()
            if settings.smtp_username:
                smtp.login(settings.smtp_username, settings.smtp_password or "")
            smtp.send_message(message)
    except (OSError, smtplib.SMTPException, TimeoutError) as exc:
        raise EmailDeliveryError("O serviço de e-mail não está disponível.") from exc
