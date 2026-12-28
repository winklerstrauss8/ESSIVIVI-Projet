from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole
from app.schemas.user import UserRead


router = APIRouter(
    prefix="/api/v1/utilisateurs",
    tags=["Utilisateurs"],
)


@router.get(
    "/",
    response_model=list[UserRead],
)
def list_users(
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    """Liste accessible uniquement aux gestionnaires."""

    statement = select(User).order_by(User.created_at)

    return db.scalars(statement).all()