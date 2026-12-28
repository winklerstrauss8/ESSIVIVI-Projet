from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.historique_prix import HistoriquePrix
from app.models.produit import Produit


CENTIME = Decimal("0.01")


def get_price_at(
    db: Session,
    id_produit: UUID,
    date_reference: datetime | None = None,
) -> Decimal:
    """Retourne le prix du produit en vigueur à la date demandée."""

    date_reference = date_reference or datetime.now(timezone.utc)

    historique = db.scalar(
        select(HistoriquePrix)
        .where(
            HistoriquePrix.id_produit == id_produit,
            HistoriquePrix.valide_a_partir <= date_reference,
            or_(
                HistoriquePrix.valide_jusqua.is_(None),
                HistoriquePrix.valide_jusqua > date_reference,
            ),
        )
        .order_by(HistoriquePrix.valide_a_partir.desc())
        .limit(1)
    )

    if historique is not None:
        return Decimal(str(historique.prix_unitaire)).quantize(CENTIME)

    # Compatibilité avec les produits créés avant l'historique des prix.
    produit = db.get(Produit, id_produit)
    if produit is None:
        raise ValueError("Produit introuvable.")

    return Decimal(str(produit.prix_unitaire)).quantize(CENTIME)


def change_product_price(
    db: Session,
    id_produit: UUID,
    nouveau_prix: Decimal,
) -> HistoriquePrix:
    """Modifie le prix courant et conserve les périodes précédentes."""

    nouveau_prix = Decimal(str(nouveau_prix)).quantize(
        CENTIME,
        rounding=ROUND_HALF_UP,
    )

    if nouveau_prix <= 0:
        raise ValueError("Le prix doit être supérieur à zéro.")

    produit = db.scalar(
        select(Produit)
        .where(Produit.id_produit == id_produit)
        .with_for_update()
    )

    if produit is None:
        raise ValueError("Produit introuvable.")

    maintenant = datetime.now(timezone.utc)

    ancien_prix_actif = db.scalar(
        select(HistoriquePrix)
        .where(
            HistoriquePrix.id_produit == id_produit,
            HistoriquePrix.valide_jusqua.is_(None),
        )
        .with_for_update()
    )
    if ancien_prix_actif is not None:
        prix_actif = Decimal(
            str(ancien_prix_actif.prix_unitaire)
        ).quantize(CENTIME)

        if prix_actif == nouveau_prix:
            produit.prix_unitaire = nouveau_prix
            return ancien_prix_actif
    if ancien_prix_actif is not None:
        if maintenant <= ancien_prix_actif.valide_a_partir:
            raise ValueError(
                "Attends un instant avant de modifier à nouveau ce prix."
            )
        ancien_prix_actif.valide_jusqua = maintenant

    nouveau_prix_historique = HistoriquePrix(
        id_produit=id_produit,
        prix_unitaire=nouveau_prix,
        valide_a_partir=maintenant,
    )

    produit.prix_unitaire = nouveau_prix
    db.add(nouveau_prix_historique)
    db.flush()

    return nouveau_prix_historique