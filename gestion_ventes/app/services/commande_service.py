from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.commande import Commande, LigneCommande, OrderStatus
from app.models.depot import Paiement, PaymentStatus
from app.models.produit import Produit, ProductStatus
from app.schemas.commande import CommandeCreate
from app.services.prix_service import get_price_at


CENTIME = Decimal("0.01")


def create_commande(
    db: Session,
    client_id: UUID,
    commande_data: CommandeCreate,
) -> Commande:
    """Crée une commande en calculant les montants côté serveur."""

    product_ids = {ligne.id_produit for ligne in commande_data.lignes}

    produits = db.scalars(
        select(Produit)
        .where(Produit.id_produit.in_(product_ids))
        .with_for_update()
    ).all()

    produits_par_id = {
        produit.id_produit: produit
        for produit in produits
    }

    if len(produits_par_id) != len(product_ids):
        raise ValueError("Un ou plusieurs produits sont introuvables.")

    lignes_commande: list[LigneCommande] = []
    montant_total = Decimal("0.00")

    for ligne in commande_data.lignes:
        produit = produits_par_id[ligne.id_produit]

        if produit.statut_produit != ProductStatus.DISPONIBLE:
            raise ValueError(
                f"Le produit « {produit.libelle} » n'est pas disponible."
            )

        prix = get_price_at(db, produit.id_produit)

        montant_ligne = (prix * ligne.quantite).quantize(
            CENTIME,
            rounding=ROUND_HALF_UP,
        )

        lignes_commande.append(
            LigneCommande(
                id_produit=produit.id_produit,
                quantite=ligne.quantite,
                prix_unitaire=prix,
                montant_ligne=montant_ligne,
            )
        )

        montant_total += montant_ligne

    if montant_total <= 0:
        raise ValueError(
            "Le montant total de la commande doit être positif."
        )

    commande = Commande(
        client_id=client_id,
        statut_commande=OrderStatus.SUBMITTED,
        montant_total=montant_total,
        lignes=lignes_commande,
    )

    db.add(commande)
    db.flush()

    db.add(
        Paiement(
            id_commande=commande.id_commande,
            montant=montant_total,
            statut_paiement=PaymentStatus.PENDING,
        )
    )

    db.flush()
    return commande


def get_commandes_by_client(
    db: Session,
    client_id: UUID,
) -> list[Commande]:
    """Retourne les commandes du client avec leurs lignes."""

    commandes = db.scalars(
        select(Commande)
        .options(selectinload(Commande.lignes))
        .where(Commande.client_id == client_id)
        .order_by(Commande.created_at.desc())
    ).all()

    return list(commandes)


# Alias conservé pour les routeurs qui utilisent ce nom.
list_commandes_by_client = get_commandes_by_client


def get_commande_by_client(
    db: Session,
    client_id: UUID,
    commande_id: UUID,
) -> Commande | None:
    """Retourne une commande seulement si elle appartient au client."""

    return db.scalar(
        select(Commande)
        .options(selectinload(Commande.lignes))
        .where(
            Commande.id_commande == commande_id,
            Commande.client_id == client_id,
        )
    )


def cancel_commande_by_client(
    db: Session,
    client_id: UUID,
    commande_id: UUID,
) -> Commande | None:
    """Annule une commande soumise et ses paiements encore en attente."""

    commande = get_commande_by_client(
        db,
        client_id,
        commande_id,
    )

    if commande is None:
        return None

    if commande.statut_commande != OrderStatus.SUBMITTED:
        raise ValueError(
            "Seule une commande soumise peut être annulée par le client."
        )

    paiements = db.scalars(
        select(Paiement).where(
            Paiement.id_commande == commande.id_commande
        )
    ).all()

    if any(
        paiement.statut_paiement == PaymentStatus.CONFIRMED
        for paiement in paiements
    ):
        raise ValueError(
            "Un paiement confirmé nécessite une procédure de remboursement."
        )

    commande.statut_commande = OrderStatus.CANCELLED

    for paiement in paiements:
        if paiement.statut_paiement == PaymentStatus.PENDING:
            paiement.statut_paiement = PaymentStatus.CANCELLED

    db.flush()
    return commande