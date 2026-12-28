from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.categorie import Categorie
from app.schemas.categorie import (
    CategorieCreate,
    CategorieUpdate,
)


def get_categorie(
    db: Session,
    id_categorie: UUID,
) -> Categorie | None:
    """Retourne une catégorie par son identifiant."""

    return db.get(
        Categorie,
        id_categorie,
    )


def list_categories(
    db: Session,
) -> list[Categorie]:
    """Retourne toutes les catégories."""

    statement = select(Categorie).order_by(Categorie.libelle)

    return list(db.scalars(statement).all())


def get_categorie_by_libelle(
    db: Session,
    libelle: str,
) -> Categorie | None:
    """Recherche une catégorie par son libellé."""

    statement = select(Categorie).where(
        Categorie.libelle == libelle,
    )

    return db.scalar(statement)


def create_categorie(
    db: Session,
    categorie_data: CategorieCreate,
) -> Categorie:
    """Crée une catégorie si son libellé est disponible."""

    existing_categorie = get_categorie_by_libelle(
        db,
        categorie_data.libelle,
    )

    if existing_categorie is not None:
        raise ValueError(
            "Cette catégorie existe déjà.",
        )

    categorie = Categorie(
        libelle=categorie_data.libelle,
        description=categorie_data.description,
    )

    db.add(categorie)
    db.flush()
    db.refresh(categorie)

    return categorie


def update_categorie(
    db: Session,
    categorie: Categorie,
    categorie_data: CategorieUpdate,
) -> Categorie:
    """Modifie une catégorie."""

    update_data = categorie_data.model_dump(
        exclude_unset=True,
    )

    if "libelle" in update_data:
        existing_categorie = get_categorie_by_libelle(
            db,
            update_data["libelle"],
        )

        if (
            existing_categorie is not None
            and existing_categorie.id_categorie
            != categorie.id_categorie
        ):
            raise ValueError(
                "Cette catégorie existe déjà.",
            )

    for field, value in update_data.items():
        setattr(categorie, field, value)

    db.flush()
    db.refresh(categorie)

    return categorie


def delete_categorie(
    db: Session,
    categorie: Categorie,
) -> None:
    """Supprime une catégorie."""

    db.delete(categorie)
    db.flush()