# Types SQL
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


# Autorisation de suivi, présente uniquement pendant la livraison
class AccesSuivi(Base):
    __tablename__ = "acces_suivi"

    # Numéro de commande fourni par le module commandes
    id_commande: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    id_agent: Mapped[int] = mapped_column(ForeignKey("agent_commercial.user_id"))
    # Secret remis au client de la commande
    jeton: Mapped[str] = mapped_column(String(64), unique=True)