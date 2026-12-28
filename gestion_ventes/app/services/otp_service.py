import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.otp import OtpCode


OTP_LENGTH = 6
OTP_EXPIRE_MINUTES = 5
OTP_MAX_ATTEMPTS = 5


def generate_otp_code() -> str:
    """Génère un code numérique OTP à six chiffres."""
    return f"{secrets.randbelow(1_000_000):06d}"


def create_otp(
    db: Session,
    user_id: UUID,
    purpose: str = "login",
) -> tuple[OtpCode, str]:
    """Crée un OTP et retourne l'objet ainsi que le code à envoyer."""

    code = generate_otp_code()

    otp = OtpCode(
        user_id=user_id,
        code_hash=hash_password(code),
        purpose=purpose,
        expires_at=(
            datetime.now(timezone.utc)
            + timedelta(minutes=OTP_EXPIRE_MINUTES)
        ),
    )

    db.add(otp)
    db.flush()

    return otp, code


def verify_otp(
    db: Session,
    user_id: UUID,
    code: str,
    purpose: str = "login",
) -> bool:
    """Vérifie un OTP sans permettre sa réutilisation."""

    now = datetime.now(timezone.utc)

    statement = (
        select(OtpCode)
        .where(
            OtpCode.user_id == user_id,
            OtpCode.purpose == purpose,
            OtpCode.consumed_at.is_(None),
        )
        .order_by(OtpCode.created_at.desc())
    )

    otp = db.scalar(statement)

    if otp is None:
        return False

    if otp.expires_at <= now:
        return False

    if otp.attempts >= OTP_MAX_ATTEMPTS:
        return False

    otp.attempts += 1

    if not verify_password(code, otp.code_hash):
        db.flush()
        return False

    otp.consumed_at = now
    db.flush()

    return True