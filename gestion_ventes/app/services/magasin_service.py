from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.magasin import Magasin
from app.schemas.magasin import MagasinCreate, MagasinUpdate


def get_magasin(
    db: Session,
    id_magasin: UUID,
) -> Magasin | None:
    """Retourne un magasin à partir de son identifiant."""

    return db.get(
        Magasin,
        id_magasin,
    )


def list_magasins(
    db: Session,
) -> list[Magasin]:
    """Retourne la liste des magasins."""

    statement = select(Magasin).order_by(Magasin.nom_magasin)

    return list(db.scalars(statement).all())


def create_magasin(
    db: Session,
    magasin_data: MagasinCreate,
) -> Magasin:
    """Crée un magasin."""

    magasin = Magasin(
        nom_magasin=magasin_data.nom_magasin,
        adresse=magasin_data.adresse,
        telephone=magasin_data.telephone,
    )

    db.add(magasin)
    db.flush()
    db.refresh(magasin)

    return magasin


def update_magasin(
    db: Session,
    magasin: Magasin,
    magasin_data: MagasinUpdate,
) -> Magasin:
    """Modifie les champs fournis d'un magasin."""

    update_data = magasin_data.model_dump(
        exclude_unset=True,
    )

    for field, value in update_data.items():
        setattr(magasin, field, value)

    db.flush()
    db.refresh(magasin)

    return magasin


def delete_magasin(
    db: Session,
    magasin: Magasin,
) -> None:
    """Supprime un magasin."""

    db.delete(magasin)
    db.flush()