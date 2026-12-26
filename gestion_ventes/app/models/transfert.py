from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TransfertStock(Base):
    __tablename__ = "transfert_stock"

    id_transfert: Mapped[int] = mapped_column(primary_key=True)
    id_magasin: Mapped[int] = mapped_column(ForeignKey("magasin.id_magasin"))
    id_gestionnaire: Mapped[int] = mapped_column(ForeignKey("gestionnaire.user_id"))
    id_agent: Mapped[int] = mapped_column(ForeignKey("agent_commercial.user_id"))
    date_transfert: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    details: Mapped[list["DetailTransfert"]] = relationship(
        back_populates="transfert", cascade="all, delete-orphan"
    )


class DetailTransfert(Base):
    __tablename__ = "detail_transfert"
    __table_args__ = (
        UniqueConstraint("id_transfert", "id_produit", name="uq_detail_transfert"),
        CheckConstraint("quantite_transferee > 0", name="ck_quantite_transferee"),
    )

    id_detail_transfert: Mapped[int] = mapped_column(primary_key=True)
    id_transfert: Mapped[int] = mapped_column(
        ForeignKey("transfert_stock.id_transfert")
    )
    id_produit: Mapped[int] = mapped_column(ForeignKey("produit.id_produit"))
    quantite_transferee: Mapped[int]

    transfert: Mapped[TransfertStock] = relationship(back_populates="details")