import uuid

from sqlalchemy import ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


# Autorisation de suivi pendant une livraison
class AccesSuivi(Base):
    __tablename__ = "acces_suivi"

    # Une ligne par commande
    id_commande: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("commande.id_commande", ondelete="CASCADE"), primary_key=True)
    id_agent: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("agent_commercial.user_id"))
    jeton: Mapped[str] = mapped_column(String(64), unique=True)