from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.produit import Produit
from app.models.user import User, UserRole
from app.schemas.produit import (
    ProduitCreate,
    ProduitRead,
    ProduitUpdate,
)
from app.services.produit_service import (
    create_produit,
    delete_produit,
    get_produit,
    list_produits,
    update_produit,
)


router = APIRouter(
    prefix="/api/v1/produits",
    tags=["Produits"],
)


@router.get(
    "/",
    response_model=list[ProduitRead],
)
def get_all_produits(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return list_produits(db)


@router.get(
    "/{id_produit}",
    response_model=ProduitRead,
)
def get_one_produit(
    id_produit: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    produit = get_produit(
        db,
        id_produit,
    )

    if produit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produit introuvable.",
        )

    return produit


@router.post(
    "/",
    response_model=ProduitRead,
    status_code=status.HTTP_201_CREATED,
)
def create_one_produit(
    produit_data: ProduitCreate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    try:
        produit = create_produit(
            db,
            produit_data,
        )

        db.commit()
        db.refresh(produit)

        return produit

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.put(
    "/{id_produit}",
    response_model=ProduitRead,
)
def update_one_produit(
    id_produit: UUID,
    produit_data: ProduitUpdate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    produit = get_produit(
        db,
        id_produit,
    )

    if produit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produit introuvable.",
        )

    try:
        produit = update_produit(
            db,
            produit,
            produit_data,
        )

        db.commit()
        db.refresh(produit)

        return produit

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.delete(
    "/{id_produit}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_one_produit(
    id_produit: UUID,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    produit = get_produit(
        db,
        id_produit,
    )

    if produit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produit introuvable.",
        )

    delete_produit(
        db,
        produit,
    )

    db.commit()