from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.depot import (
    Depot,
    DepotStatus,
    LigneDepot,
    Paiement,
    PaymentStatus,
)
from app.models.produit import Produit, ProductStatus
from app.schemas.depot import DepotCreate
from app.services.prix_service import get_price_at


CENTIME = Decimal("0.01")


def create_depot(
    db: Session,
    depot_data: DepotCreate,
) -> Depot:
    """Crée un dépôt et son paiement; les prix viennent du serveur."""

    existing = db.scalar(
        select(Depot)
        .options(
            selectinload(Depot.lignes),
            selectinload(Depot.paiements),
        )
        .where(Depot.idempotency_key == depot_data.idempotency_key)
    )

    if existing is not None:
        anciennes_lignes = sorted(
            (str(ligne.id_produit), ligne.quantite)
            for ligne in existing.lignes
        )
        lignes_reçues = sorted(
            (str(item.product_id), item.quantity)
            for item in depot_data.items
        )

        if (
            existing.client_id != depot_data.client_id
            or existing.deposit_point_id != depot_data.deposit_point_id
            or anciennes_lignes != lignes_reçues
        ):
            raise ValueError(
                "Cette clé d'idempotence a déjà été utilisée "
                "pour une autre demande."
            )

        return existing

    product_ids = {item.product_id for item in depot_data.items}

    produits = db.scalars(
        select(Produit)
        .where(Produit.id_produit.in_(product_ids))
        .with_for_update()
    ).all()

    produits_par_id = {produit.id_produit: produit for produit in produits}

    if len(produits_par_id) != len(product_ids):
        raise ValueError("Un ou plusieurs produits sont introuvables.")

    depot = Depot(
        idempotency_key=depot_data.idempotency_key,
        client_id=depot_data.client_id,
        deposit_point_id=depot_data.deposit_point_id,
        captured_at=depot_data.captured_at,
        statut_depot=DepotStatus.ACCEPTED,
        devise="XOF",
        montant_total=Decimal("0.00"),
    )

    montant_total = Decimal("0.00")

    for item in depot_data.items:
        produit = produits_par_id[item.product_id]

        if produit.statut_produit != ProductStatus.DISPONIBLE:
            raise ValueError(
                f"Le produit « {produit.libelle} » n'est pas disponible."
            )

        prix = get_price_at(db, produit.id_produit)
        montant_ligne = (prix * item.quantity).quantize(
            CENTIME,
            rounding=ROUND_HALF_UP,
        )
        montant_total += montant_ligne

        depot.lignes.append(
            LigneDepot(
                id_produit=produit.id_produit,
                quantite=item.quantity,
                prix_unitaire=prix,
                montant_ligne=montant_ligne,
            )
        )

    if montant_total <= 0:
        raise ValueError("Le montant total du dépôt doit être positif.")

    depot.montant_total = montant_total
    depot.paiements.append(
        Paiement(
            montant=montant_total,
            statut_paiement=PaymentStatus.PENDING,
        )
    )

    db.add(depot)
    db.flush()

    return depot