import smtplib
from email.message import EmailMessage

from app.core.config import settings


def send_otp_email(
    recipient_email: str,
    code: str,
) -> None:
    """Envoie le code OTP par e-mail via SMTP."""

    if not settings.smtp_host:
        raise RuntimeError(
            "SMTP non configuré. Renseignez SMTP_HOST dans le fichier .env."
        )

    message = EmailMessage()

    message["Subject"] = "Votre code de vérification ESSIVIVI"
    message["From"] = settings.smtp_from_email
    message["To"] = recipient_email

    message.set_content(
        f"""Bonjour,

Votre code de vérification ESSIVIVI est :

{code}

Ce code expire dans 5 minutes et ne peut être utilisé qu'une seule fois.

Si vous n'êtes pas à l'origine de cette demande, ignorez cet e-mail.

Cordialement,
ESSIVIVI-SARL
"""
    )

    with smtplib.SMTP(
        settings.smtp_host,
        settings.smtp_port,
    ) as smtp:
        if settings.smtp_use_tls:
            smtp.starttls()

        if settings.smtp_username and settings.smtp_password:
            smtp.login(
                settings.smtp_username,
                settings.smtp_password,
            )

        smtp.send_message(message)