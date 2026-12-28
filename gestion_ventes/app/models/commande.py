import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class OrderStatus(str, enum.Enum):
    SUBMITTED = "SUBMITTED"
    APPROVED = "APPROVED"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    DELIVERED = "DELIVERED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


class Commande(Base):
    __tablename__ = "commande"
    __table_args__ = (
        CheckConstraint("montant_total >= 0", name="ck_commande_montant_total"),
    )

    id_commande: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    client_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("utilisateur.user_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    statut_commande: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, name="order_status"),
        nullable=False,
        default=OrderStatus.SUBMITTED,
    )

    montant_total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    lignes: Mapped[list["LigneCommande"]] = relationship(
        back_populates="commande",
        cascade="all, delete-orphan",
    )


class LigneCommande(Base):
    __tablename__ = "ligne_commande"
    __table_args__ = (
        CheckConstraint("quantite > 0", name="ck_ligne_commande_quantite_positive"),
        CheckConstraint("prix_unitaire >= 0", name="ck_ligne_commande_prix_nonnegatif"),
        CheckConstraint("montant_ligne >= 0", name="ck_ligne_commande_montant_nonnegatif"),
    )

    id_ligne_commande: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    id_commande: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("commande.id_commande", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    id_produit: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("produit.id_produit", ondelete="RESTRICT"),
        nullable=False,
    )

    quantite: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    prix_unitaire: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    montant_ligne: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    commande: Mapped["Commande"] = relationship(
        back_populates="lignes",
    )