from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole
from app.schemas.commande import CommandeCreate, CommandeRead
from app.services.commande_service import (
    cancel_commande_by_client,
    create_commande,
    get_commande_by_client,
    list_commandes_by_client,
)


router = APIRouter(
    prefix="/api/v1/commandes",
    tags=["Commandes"],
)


@router.post(
    "/",
    response_model=CommandeRead,
    status_code=status.HTTP_201_CREATED,
)
def post_commande(
    commande_data: CommandeCreate,
    current_user: User = Depends(
        require_roles(UserRole.CLIENT),
    ),
    db: Session = Depends(get_db),
):
    try:
        commande = create_commande(
            db,
            current_user.user_id,
            commande_data,
        )
        db.commit()
        db.refresh(commande)
        return commande

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.get(
    "/mes-commandes",
    response_model=list[CommandeRead],
)
def get_mes_commandes(
    current_user: User = Depends(
        require_roles(UserRole.CLIENT),
    ),
    db: Session = Depends(get_db),
):
    return list_commandes_by_client(
        db,
        current_user.user_id,
    )
@router.get(
    "/{id_commande}",
    response_model=CommandeRead,
)
def get_ma_commande(
    id_commande: UUID,
    current_user: User = Depends(
        require_roles(UserRole.CLIENT),
    ),
    db: Session = Depends(get_db),
):
    commande = get_commande_by_client(
        db,
        current_user.user_id,
        id_commande,
    )

    if commande is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Commande introuvable.",
        )

    return commande
@router.patch(
    "/{id_commande}/cancel",
    response_model=CommandeRead,
)
def cancel_ma_commande(
    id_commande: UUID,
    current_user: User = Depends(
        require_roles(UserRole.CLIENT),
    ),
    db: Session = Depends(get_db),
):
    try:
        commande = cancel_commande_by_client(
            db,
            current_user.user_id,
            id_commande,
        )

        if commande is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Commande introuvable.",
            )

        db.commit()
        db.refresh(commande)
        return commande

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error