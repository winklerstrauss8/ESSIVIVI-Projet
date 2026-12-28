from sqlalchemy import or_, select

from app.models.agent_commercial import AgentCommercial
from app.models.user import User
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.agent_commercial import AgentCommercial
from app.models.gestionnaire import Gestionnaire
from app.models.magasin import Magasin
from app.models.user import User, UserRole


def _get_user_and_magasin(
    db: Session,
    user_id: UUID,
    id_magasin: UUID,
) -> tuple[User, Magasin]:
    user = db.get(
        User,
        user_id,
    )

    if user is None:
        raise ValueError(
            "Utilisateur introuvable.",
        )

    magasin = db.get(
        Magasin,
        id_magasin,
    )

    if magasin is None:
        raise ValueError(
            "Magasin introuvable.",
        )

    return user, magasin


def assign_gestionnaire(
    db: Session,
    user_id: UUID,
    id_magasin: UUID,
) -> Gestionnaire:
    """Affecte un utilisateur au rôle gestionnaire."""

    user, _ = _get_user_and_magasin(
        db,
        user_id,
        id_magasin,
    )

    if user.role == UserRole.AGENT:
        raise ValueError(
            "Un agent ne peut pas devenir gestionnaire automatiquement.",
        )

    existing_assignment = db.get(
        Gestionnaire,
        user_id,
    )

    if existing_assignment is not None:
        raise ValueError(
            "Cet utilisateur est déjà gestionnaire.",
        )

    user.role = UserRole.GESTIONNAIRE

    gestionnaire = Gestionnaire(
        user_id=user_id,
        id_magasin=id_magasin,
    )

    db.add(gestionnaire)
    db.flush()
    db.refresh(gestionnaire)

    return gestionnaire


def assign_agent(
    db: Session,
    user_id: UUID,
    id_magasin: UUID,
) -> AgentCommercial:
    """Affecte un utilisateur au rôle agent commercial."""

    user, _ = _get_user_and_magasin(
        db,
        user_id,
        id_magasin,
    )

    if user.role == UserRole.GESTIONNAIRE:
        raise ValueError(
            "Un gestionnaire ne peut pas devenir agent automatiquement.",
        )

    existing_assignment = db.get(
        AgentCommercial,
        user_id,
    )

    if existing_assignment is not None:
        raise ValueError(
            "Cet utilisateur est déjà agent commercial.",
        )

    user.role = UserRole.AGENT

    agent = AgentCommercial(
        user_id=user_id,
        id_magasin=id_magasin,
    )

    db.add(agent)
    db.flush()
    db.refresh(agent)

    return agent
def list_users_by_magasin(
    db: Session,
    id_magasin: UUID,
) -> list[User]:
    """Retourne les utilisateurs affectés à un magasin."""

    statement = (
        select(User)
        .outerjoin(
            Gestionnaire,
            User.user_id == Gestionnaire.user_id,
        )
        .outerjoin(
            AgentCommercial,
            User.user_id == AgentCommercial.user_id,
        )
        .where(
            or_(
                Gestionnaire.id_magasin == id_magasin,
                AgentCommercial.id_magasin == id_magasin,
            )
        )
        .order_by(User.nom)
    )

    return list(db.scalars(statement).all())