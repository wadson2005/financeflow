import smtplib
from email.message import EmailMessage

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

_SMTP_TIMEOUT_SECONDS = 5


def send_email(*, to: str, subject: str, body: str) -> bool:
    """Best-effort send: never raises, so a broken/unconfigured SMTP setup
    never breaks the request that triggered it (there is no background job
    queue in this stack — alerts trigger email inline when generated).
    Returns whether the message was actually sent.
    """
    settings = get_settings()
    if not settings.smtp_configured:
        logger.info("SMTP not configured, skipping email to %s: %s", to, subject)
        return False

    message = EmailMessage()
    message["From"] = settings.email_from
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    try:
        smtp_client = smtplib.SMTP(
            settings.smtp_host, settings.smtp_port, timeout=_SMTP_TIMEOUT_SECONDS
        )
        with smtp_client as smtp:
            smtp.starttls()
            if settings.smtp_user:
                smtp.login(settings.smtp_user, settings.smtp_password)
            smtp.send_message(message)
        return True
    except (OSError, smtplib.SMTPException):
        logger.exception("Failed to send email to %s", to)
        return False
