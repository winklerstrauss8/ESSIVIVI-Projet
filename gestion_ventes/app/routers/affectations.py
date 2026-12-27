
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole
from app.schemas.affectation import (
    AffectationMagasinCreate,
    AffectationMagasinRead,
)
from app.services.affectation_service import (
    assign_agent,
    assign_gestionnaire,
)
from app.schemas.user import UserRead
from app.services.affectation_service import (
    assign_agent,
    assign_gestionnaire,
    list_users_by_magasin,
)


router = APIRouter(
    prefix="/api/v1/affectations",
    tags=["Affectations"],
)


@router.post(
    "/gestionnaires",
    response_model=AffectationMagasinRead,
    status_code=status.HTTP_201_CREATED,
)
def affecter_gestionnaire(
    affectation_data: AffectationMagasinCreate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    try:
        gestionnaire = assign_gestionnaire(
            db,
            affectation_data.user_id,
            affectation_data.id_magasin,
        )

        db.commit()

        return AffectationMagasinRead(
            user_id=gestionnaire.user_id,
            id_magasin=gestionnaire.id_magasin,
            role=UserRole.GESTIONNAIRE.value,
        )

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.post(
    "/agents",
    response_model=AffectationMagasinRead,
    status_code=status.HTTP_201_CREATED,
)
def affecter_agent(
    affectation_data: AffectationMagasinCreate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    try:
        agent = assign_agent(
            db,
            affectation_data.user_id,
            affectation_data.id_magasin,
        )

        db.commit()

        return AffectationMagasinRead(
            user_id=agent.user_id,
            id_magasin=agent.id_magasin,
            role=UserRole.AGENT.value,
        )

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

@router.get(
    "/magasins/{id_magasin}/utilisateurs",
    response_model=list[UserRead],
)
def get_users_by_magasin(
    id_magasin: UUID,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    return list_users_by_magasin(
        db,
        id_magasin,
    )