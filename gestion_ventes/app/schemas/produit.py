from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from app.models.produit import ProductStatus


class ProduitCreate(BaseModel):
    id_categorie: UUID

    libelle: str = Field(
        min_length=2,
        max_length=150,
    )

    description: str | None = None

    prix_unitaire: Decimal = Field(
        gt=0,
        decimal_places=2,
        max_digits=12,
    )

    statut_produit: ProductStatus = ProductStatus.DISPONIBLE

    @field_validator("prix_unitaire")
    @classmethod
    def validate_price(
        cls,
        value: Decimal,
    ) -> Decimal:
        if value <= 0:
            raise ValueError(
                "Le prix unitaire doit être supérieur à zéro.",
            )

        return value


class ProduitUpdate(BaseModel):
    id_categorie: UUID | None = None

    libelle: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    description: str | None = None

    prix_unitaire: Decimal | None = Field(
        default=None,
        gt=0,
        decimal_places=2,
        max_digits=12,
    )

    statut_produit: ProductStatus | None = None

    @field_validator("prix_unitaire")
    @classmethod
    def validate_price(
        cls,
        value: Decimal | None,
    ) -> Decimal | None:
        if value is not None and value <= 0:
            raise ValueError(
                "Le prix unitaire doit être supérieur à zéro.",
            )

        return value


class ProduitRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id_produit: UUID
    id_categorie: UUID
    libelle: str
    description: str | None
    prix_unitaire: Decimal
    statut_produit: ProductStatus
    created_at: datetime