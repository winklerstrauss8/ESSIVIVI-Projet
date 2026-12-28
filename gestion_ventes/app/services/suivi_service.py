# Identifiants universels
from uuid import UUID
# Génération de secrets
import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.suivi import AccesSuivi


# À appeler au début de la livraison
def ouvrir_suivi(db: Session, id_commande: UUID, id_agent: UUID) -> str:
    acces = db.get(AccesSuivi, id_commande)
    if acces is None:
        acces = AccesSuivi(id_commande=id_commande)
        db.add(acces)
    acces.id_agent = id_agent
    # Jeton impossible à deviner
    acces.jeton = secrets.token_urlsafe(32)
    db.flush()
    return acces.jeton


# À appeler à la clôture ou à l'annulation
def fermer_suivi(db: Session, id_commande: UUID) -> None:
    acces = db.get(AccesSuivi, id_commande)
    if acces is not None:
        db.delete(acces)
        db.flush()


# Vrai si le jeton donne accès à cet agent
def est_autorise(db: Session, id_agent: UUID, jeton: str) -> bool:
    requete = select(AccesSuivi.id_commande).where(
        AccesSuivi.id_agent == id_agent, AccesSuivi.jeton == jeton
    )
    return db.scalar(requete) is not None



# Commande à laquelle appartient un jeton
def commande_du_jeton(db: Session, jeton: str) -> UUID | None:
    return db.scalar(select(AccesSuivi.id_commande).where(AccesSuivi.jeton == jeton))