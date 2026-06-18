"""SMTP email sender for password reset."""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.config import get_settings

logger = logging.getLogger(__name__)


class EmailNotConfiguredError(Exception):
    """SMTP is not configured."""


def _ensure_smtp_configured() -> None:
    settings = get_settings()
    if not settings.SMTP_HOST or not settings.SMTP_FROM:
        raise EmailNotConfiguredError(
            "Email service is not configured. Set SMTP_HOST and SMTP_FROM in samsung.env."
        )


def send_password_reset_email(to_email: str, reset_token: str) -> None:
    """Send a password reset link to the user."""
    _ensure_smtp_configured()
    settings = get_settings()
    reset_url = f"{settings.FRONTEND_URL.rstrip('/')}/reset?token={reset_token}"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "DeepCare — Password Reset"
    msg["From"] = settings.SMTP_FROM
    msg["To"] = to_email

    text = (
        f"You requested a password reset for your DeepCare account.\n\n"
        f"Reset your password here (link expires in {settings.RESET_TOKEN_EXPIRE_MINUTES} minutes):\n"
        f"{reset_url}\n\n"
        "If you did not request this, ignore this email."
    )
    html = (
        f"<p>You requested a password reset for your DeepCare account.</p>"
        f"<p><a href=\"{reset_url}\">Reset your password</a> "
        f"(expires in {settings.RESET_TOKEN_EXPIRE_MINUTES} minutes).</p>"
        f"<p>If you did not request this, ignore this email.</p>"
    )
    msg.attach(MIMEText(text, "plain"))
    msg.attach(MIMEText(html, "html"))

    try:
        if settings.SMTP_TLS:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.starttls()
        else:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_FROM, [to_email], msg.as_string())
        server.quit()
        logger.info("Password reset email sent to %s", to_email)
    except smtplib.SMTPException as exc:
        logger.error("Failed to send password reset email: %s", exc)
        raise EmailNotConfiguredError("Failed to send password reset email.") from exc
