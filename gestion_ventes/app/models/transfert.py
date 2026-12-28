import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


# Transfert d'un magasin vers un agent
class TransfertStock(Base):
    __tablename__ = "transfert_stock"

    id_transfert: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    id_magasin: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("magasin.id_magasin"))
    id_gestionnaire: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("gestionnaire.user_id"))
    id_agent: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("agent_commercial.user_id"))
    date_transfert: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    details: Mapped[list["DetailTransfert"]] = relationship(
        back_populates="transfert", cascade="all, delete-orphan")


# Produit et quantité transférés
class DetailTransfert(Base):
    __tablename__ = "detail_transfert"
    __table_args__ = (
        UniqueConstraint("id_transfert", "id_produit", name="uq_detail_transfert"),
        CheckConstraint("quantite_transferee > 0", name="ck_quantite_transferee"),
    )

    id_detail_transfert: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    id_transfert: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("transfert_stock.id_transfert"))
    id_produit: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("produit.id_produit"))
    quantite_transferee: Mapped[int]
    transfert: Mapped[TransfertStock] = relationship(back_populates="details")