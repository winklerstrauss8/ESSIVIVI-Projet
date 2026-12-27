from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_roles
from app.models.magasin import Magasin
from app.models.user import User, UserRole
from app.schemas.magasin import (
    MagasinCreate,
    MagasinRead,
    MagasinUpdate,
)
from app.services.magasin_service import (
    create_magasin,
    delete_magasin,
    get_magasin,
    list_magasins,
    update_magasin,
)


router = APIRouter(
    prefix="/api/v1/magasins",
    tags=["Magasins"],
)


@router.get(
    "/",
    response_model=list[MagasinRead],
)
def get_all_magasins(
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.AGENT,
        ),
    ),
    db: Session = Depends(get_db),
):
    return list_magasins(db)


@router.get(
    "/{id_magasin}",
    response_model=MagasinRead,
)
def get_one_magasin(
    id_magasin: UUID,
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.AGENT,
        ),
    ),
    db: Session = Depends(get_db),
):
    magasin = get_magasin(
        db,
        id_magasin,
    )

    if magasin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magasin introuvable.",
        )

    return magasin


@router.post(
    "/",
    response_model=MagasinRead,
    status_code=status.HTTP_201_CREATED,
)
def create_one_magasin(
    magasin_data: MagasinCreate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    magasin = create_magasin(
        db,
        magasin_data,
    )

    db.commit()
    db.refresh(magasin)

    return magasin


@router.put(
    "/{id_magasin}",
    response_model=MagasinRead,
)
def update_one_magasin(
    id_magasin: UUID,
    magasin_data: MagasinUpdate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    magasin = get_magasin(
        db,
        id_magasin,
    )

    if magasin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magasin introuvable.",
        )

    magasin = update_magasin(
        db,
        magasin,
        magasin_data,
    )

    db.commit()
    db.refresh(magasin)

    return magasin


@router.delete(
    "/{id_magasin}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_one_magasin(
    id_magasin: UUID,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    magasin = get_magasin(
        db,
        id_magasin,
    )

    if magasin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magasin introuvable.",
        )

    delete_magasin(
        db,
        magasin,
    )

    db.commit()