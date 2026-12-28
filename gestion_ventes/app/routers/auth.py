from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.otp import OtpMessage, OtpVerify
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserLogin, UserRead
from app.services.email_service import send_otp_email
from app.services.otp_service import (
    create_otp,
    verify_otp,
)
from app.services.user_service import (
    authenticate_user,
    create_user,
    get_user_by_email,
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentification"],
)


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    try:
        user = create_user(
            db,
            user_data,
        )

        db.commit()
        db.refresh(user)

        return user

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.post(
    "/login",
    response_model=OtpMessage,
)
def login(
    login_data: UserLogin,
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db,
        login_data.email,
        login_data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou mot de passe incorrect.",
        )

    otp, code = create_otp(
        db,
        user.user_id,
        purpose="login",
    )

    try:
        send_otp_email(
            user.email,
            code,
        )

        db.commit()

    except RuntimeError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error

    return OtpMessage(
        message="Un code de vérification a été envoyé par e-mail.",
    )


@router.post(
    "/verify-otp",
    response_model=Token,
)
def verify_login_otp(
    otp_data: OtpVerify,
    db: Session = Depends(get_db),
):
    user = get_user_by_email(
        db,
        otp_data.email,
    )

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur invalide.",
        )

    is_valid = verify_otp(
        db,
        user.user_id,
        otp_data.code,
        purpose="login",
    )

    db.commit()

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Code OTP invalide, expiré ou déjà utilisé.",
        )

    access_token = create_access_token(
        str(user.user_id),
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
    )


@router.get(
    "/me",
    response_model=UserRead,
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    """Retourne le profil de l'utilisateur connecté."""
    return current_user