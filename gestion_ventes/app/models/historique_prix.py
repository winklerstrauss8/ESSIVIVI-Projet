import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class HistoriquePrix(Base):
    __tablename__ = "historique_prix"
    __table_args__ = (
        CheckConstraint(
            "prix_unitaire >= 0",
            name="ck_historique_prix_nonnegatif",
        ),
        CheckConstraint(
            "valide_jusqua IS NULL OR valide_jusqua > valide_a_partir",
            name="ck_historique_prix_dates_valides",
        ),
    )

    id_historique_prix: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    id_produit: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("produit.id_produit", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    prix_unitaire: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    valide_a_partir: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    valide_jusqua: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )