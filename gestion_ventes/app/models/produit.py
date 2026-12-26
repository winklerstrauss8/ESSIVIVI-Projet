import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ProductStatus(str, enum.Enum):
    DISPONIBLE = "disponible"
    INDISPONIBLE = "indisponible"
    ARCHIVE = "archive"


class Produit(Base):
    __tablename__ = "produit"

    id_produit: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    id_categorie: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "categorie.id_categorie",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    libelle: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    prix_unitaire: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    statut_produit: Mapped[ProductStatus] = mapped_column(
        Enum(ProductStatus, name="product_status"),
        nullable=False,
        default=ProductStatus.DISPONIBLE,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )