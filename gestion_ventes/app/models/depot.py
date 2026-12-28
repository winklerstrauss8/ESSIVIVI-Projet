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
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class DepotStatus(str, enum.Enum):
    ACCEPTED = "ACCEPTED"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class PaymentStatus(str, enum.Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class Depot(Base):
    __tablename__ = "depot"
    __table_args__ = (
        CheckConstraint("montant_total >= 0", name="ck_depot_montant_total"),
    )

    id_depot: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    idempotency_key: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        unique=True,
        nullable=False,
    )

    client_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("utilisateur.user_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # L'identifiant est gardé sans clé étrangère, car le modèle du point
    # de dépôt relève de la partie terrain et doit être raccordé avec le membre 2.
    deposit_point_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    server_received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    statut_depot: Mapped[DepotStatus] = mapped_column(
        Enum(DepotStatus, name="depot_status"),
        nullable=False,
        default=DepotStatus.ACCEPTED,
    )

    devise: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="XOF",
    )

    montant_total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
    )

    lignes: Mapped[list["LigneDepot"]] = relationship(
        back_populates="depot",
        cascade="all, delete-orphan",
    )

    paiements: Mapped[list["Paiement"]] = relationship(
        back_populates="depot",
        cascade="all, delete-orphan",
    )


class LigneDepot(Base):
    __tablename__ = "ligne_depot"
    __table_args__ = (
        CheckConstraint("quantite > 0", name="ck_ligne_depot_quantite_positive"),
        CheckConstraint("prix_unitaire >= 0", name="ck_ligne_depot_prix_nonnegatif"),
        CheckConstraint("montant_ligne >= 0", name="ck_ligne_depot_montant_nonnegatif"),
    )

    id_ligne_depot: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    id_depot: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("depot.id_depot", ondelete="CASCADE"),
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

    depot: Mapped["Depot"] = relationship(
        back_populates="lignes",
    )


class Paiement(Base):
    __tablename__ = "paiement"
    __table_args__ = (
        CheckConstraint("montant > 0", name="ck_paiement_montant_positif"),
        CheckConstraint(
            "(id_depot IS NOT NULL AND id_commande IS NULL) OR "
            "(id_depot IS NULL AND id_commande IS NOT NULL)",
            name="ck_paiement_une_seule_operation",
        ),
    )

    id_paiement: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    id_depot: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("depot.id_depot", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    id_commande: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("commande.id_commande", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    montant: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    statut_paiement: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, name="payment_status"),
        nullable=False,
        default=PaymentStatus.PENDING,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    depot: Mapped["Depot | None"] = relationship(
        back_populates="paiements",
    )