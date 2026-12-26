from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class QuantitesMixin:
    quantite_totale: Mapped[int] = mapped_column(default=0, server_default="0")
    quantite_reservee: Mapped[int] = mapped_column(default=0, server_default="0")

    @property
    def quantite_disponible(self) -> int:
        return self.quantite_totale - self.quantite_reservee


class StockMagasin(QuantitesMixin, Base):
    __tablename__ = "stock_magasin"
    __table_args__ = (
        UniqueConstraint("id_magasin", "id_produit", name="uq_stock_magasin"),
        CheckConstraint(
            "quantite_reservee >= 0 AND quantite_reservee <= quantite_totale",
            name="ck_stock_magasin_quantites",
        ),
    )

    id_stock_magasin: Mapped[int] = mapped_column(primary_key=True)
    id_magasin: Mapped[int] = mapped_column(ForeignKey("magasin.id_magasin"))
    id_produit: Mapped[int] = mapped_column(ForeignKey("produit.id_produit"))


class StockAgent(QuantitesMixin, Base):
    __tablename__ = "stock_agent"
    __table_args__ = (
        UniqueConstraint("id_agent", "id_produit", name="uq_stock_agent"),
        CheckConstraint(
            "quantite_reservee >= 0 AND quantite_reservee <= quantite_totale",
            name="ck_stock_agent_quantites",
        ),
    )

    id_stock_agent: Mapped[int] = mapped_column(primary_key=True)
    id_agent: Mapped[int] = mapped_column(ForeignKey("agent_commercial.user_id"))
    id_produit: Mapped[int] = mapped_column(ForeignKey("produit.id_produit"))