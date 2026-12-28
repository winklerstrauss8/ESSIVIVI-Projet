from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session
from app.services.prix_service import change_product_price
from app.models.categorie import Categorie
from app.models.produit import Produit
from app.schemas.produit import (
    ProduitCreate,
    ProduitUpdate,
)


def get_produit(
    db: Session,
    id_produit: UUID,
) -> Produit | None:
    """Retourne un produit par son identifiant."""

    return db.get(
        Produit,
        id_produit,
    )


def list_produits(
    db: Session,
) -> list[Produit]:
    """Retourne les produits du catalogue."""

    statement = select(Produit).order_by(Produit.libelle)

    return list(db.scalars(statement).all())


def verify_categorie_exists(
    db: Session,
    id_categorie: UUID,
) -> None:
    """Vérifie qu'une catégorie existe."""

    categorie = db.get(
        Categorie,
        id_categorie,
    )

    if categorie is None:
        raise ValueError(
            "La catégorie indiquée n'existe pas.",
        )


def create_produit(
    db: Session,
    produit_data: ProduitCreate,
) -> Produit:
    """Crée un produit après vérification de sa catégorie."""

    verify_categorie_exists(
        db,
        produit_data.id_categorie,
    )

    produit = Produit(
        id_categorie=produit_data.id_categorie,
        libelle=produit_data.libelle,
        description=produit_data.description,
        prix_unitaire=produit_data.prix_unitaire,
        statut_produit=produit_data.statut_produit,
    )

    db.add(produit)
    db.flush()
    db.refresh(produit)
    change_product_price(
        db,
        produit.id_produit,
        produit_data.prix_unitaire,
    )

    db.refresh(produit)

    return produit


def update_produit(
    db: Session,
    produit: Produit,
    produit_data: ProduitUpdate,
) -> Produit:
    """Modifie un produit."""

    update_data = produit_data.model_dump(
        exclude_unset=True,
    )
    if "prix_unitaire" in update_data:
        nouveau_prix = update_data.pop("prix_unitaire")

        if nouveau_prix is None:
            raise ValueError("Le prix unitaire ne peut pas être vide.")

        change_product_price(
            db,
            produit.id_produit,
            nouveau_prix,
        )

    if "id_categorie" in update_data:
        verify_categorie_exists(
            db,
            update_data["id_categorie"],
        )

    for field, value in update_data.items():
        setattr(produit, field, value)

    db.flush()
    db.refresh(produit)

    return produit


def delete_produit(
    db: Session,
    produit: Produit,
) -> None:
    """Supprime un produit."""

    db.delete(produit)
    db.flush()