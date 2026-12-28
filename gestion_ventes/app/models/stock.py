# Identifiants universels
import uuid

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


# Colonnes communes aux deux stocks
class QuantitesMixin:
    quantite_totale: Mapped[int] = mapped_column(default=0, server_default="0")
    quantite_reservee: Mapped[int] = mapped_column(default=0, server_default="0")

    # Disponible = total - réservé
    @property
    def quantite_disponible(self) -> int:
        return self.quantite_totale - self.quantite_reservee


# Stock d'un produit dans un magasin
class StockMagasin(QuantitesMixin, Base):
    __tablename__ = "stock_magasin"
    __table_args__ = (
        UniqueConstraint("id_magasin", "id_produit", name="uq_stock_magasin"),
        CheckConstraint("quantite_reservee >= 0 AND quantite_reservee <= quantite_totale",
                        name="ck_stock_magasin_quantites"),
    )

    id_stock_magasin: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    id_magasin: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("magasin.id_magasin"))
    id_produit: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("produit.id_produit"))


# Stock détenu par un agent
class StockAgent(QuantitesMixin, Base):
    __tablename__ = "stock_agent"
    __table_args__ = (
        UniqueConstraint("id_agent", "id_produit", name="uq_stock_agent"),
        CheckConstraint("quantite_reservee >= 0 AND quantite_reservee <= quantite_totale",
                        name="ck_stock_agent_quantites"),
    )

    id_stock_agent: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    id_agent: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("agent_commercial.user_id"))
    id_produit: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("produit.id_produit"))