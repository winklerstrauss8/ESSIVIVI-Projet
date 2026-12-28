from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User, UserRole
from app.schemas.categorie import (
    CategorieCreate,
    CategorieRead,
    CategorieUpdate,
)
from app.services.categorie_service import (
    create_categorie,
    delete_categorie,
    get_categorie,
    list_categories,
    update_categorie,
)


router = APIRouter(
    prefix="/api/v1/categories",
    tags=["Catégories"],
)


@router.get(
    "/",
    response_model=list[CategorieRead],
)
def get_all_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return list_categories(db)


@router.get(
    "/{id_categorie}",
    response_model=CategorieRead,
)
def get_one_categorie(
    id_categorie: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    categorie = get_categorie(
        db,
        id_categorie,
    )

    if categorie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable.",
        )

    return categorie


@router.post(
    "/",
    response_model=CategorieRead,
    status_code=status.HTTP_201_CREATED,
)
def create_one_categorie(
    categorie_data: CategorieCreate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    try:
        categorie = create_categorie(
            db,
            categorie_data,
        )

        db.commit()
        db.refresh(categorie)

        return categorie

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.put(
    "/{id_categorie}",
    response_model=CategorieRead,
)
def update_one_categorie(
    id_categorie: UUID,
    categorie_data: CategorieUpdate,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    categorie = get_categorie(
        db,
        id_categorie,
    )

    if categorie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable.",
        )

    try:
        categorie = update_categorie(
            db,
            categorie,
            categorie_data,
        )

        db.commit()
        db.refresh(categorie)

        return categorie

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.delete(
    "/{id_categorie}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_one_categorie(
    id_categorie: UUID,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE),
    ),
    db: Session = Depends(get_db),
):
    categorie = get_categorie(
        db,
        id_categorie,
    )

    if categorie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable.",
        )

    delete_categorie(
        db,
        categorie,
    )

    db.commit()