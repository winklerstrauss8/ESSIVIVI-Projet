from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate


def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:
    """Retourne un utilisateur à partir de son adresse e-mail."""
    statement = select(User).where(User.email == email)

    return db.scalar(statement)


def create_user(
    db: Session,
    user_data: UserCreate,
    role: UserRole = UserRole.CLIENT,
) -> User:
    """Crée un utilisateur avec un mot de passe hashé."""

    existing_user = get_user_by_email(
        db,
        user_data.email,
    )

    if existing_user is not None:
        raise ValueError("Cette adresse e-mail est déjà utilisée.")

    user = User(
        nom=user_data.nom,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        role=role,
    )

    db.add(user)
    db.flush()
    db.refresh(user)

    return user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    """Vérifie l'e-mail et le mot de passe d'un utilisateur."""

    user = get_user_by_email(
        db,
        email,
    )

    if user is None:
        return None

    if not user.is_active:
        return None

    if not verify_password(
        password,
        user.password_hash,
    ):
        return None

    return user