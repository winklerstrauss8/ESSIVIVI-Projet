from uuid import UUID

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_roles
from app.models.agent_commercial import AgentCommercial
from app.models.gestionnaire import Gestionnaire
from app.models.user import User, UserRole


# Profil du gestionnaire connecté
def gestionnaire_connecte(
    user: User = Depends(require_roles(UserRole.GESTIONNAIRE)),
    db: Session = Depends(get_db),
) -> Gestionnaire:
    profil = db.get(Gestionnaire, user.user_id)
    if profil is None:
        raise HTTPException(403, "Profil gestionnaire introuvable.")
    return profil


# Refuse un autre magasin
def verifier_magasin(gerant: Gestionnaire, id_magasin: UUID) -> None:
    if gerant.id_magasin != id_magasin:
        raise HTTPException(403, "Accès interdit à ce magasin.")


# L'agent lui-même, ou le gestionnaire de son magasin
def verifier_acces_agent(db: Session, user: User, id_agent: UUID) -> None:
    if user.role == UserRole.AGENT and user.user_id == id_agent:
        return
    if user.role == UserRole.GESTIONNAIRE:
        gerant = db.get(Gestionnaire, user.user_id)
        agent = db.get(AgentCommercial, id_agent)
        if gerant and agent and gerant.id_magasin == agent.id_magasin:
            return
    raise HTTPException(403, "Accès interdit à cet agent.")