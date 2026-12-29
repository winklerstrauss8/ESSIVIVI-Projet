from collections.abc import Callable
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User, UserRole


bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme,
    ),
    db: Session = Depends(get_db),
) -> User:
    """Retourne l'utilisateur authentifié à partir du token JWT."""

    unauthorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expiré.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(
            credentials.credentials,
        )
    except JWTError as error:
        raise unauthorized_error from error

    subject = payload.get("sub")

    if subject is None:
        raise unauthorized_error

    try:
        user_id = UUID(subject)
    except ValueError as error:
        raise unauthorized_error from error

    user = db.get(User, user_id)

    if user is None or not user.is_active:
        raise unauthorized_error

    return user


def require_roles(
    *allowed_roles: UserRole,
) -> Callable:
    """Autorise uniquement les rôles indiqués."""

    def role_dependency(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission insuffisante.",
            )

        # Bloque les actions tant que le mot de passe est provisoire
            if getattr(current_user, "doit_changer_mot_de_passe", False) is True:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Changez d'abord votre mot de passe.",
                )

        return current_user

    return role_dependency