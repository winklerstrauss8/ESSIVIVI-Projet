from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CategorieCreate(BaseModel):
    libelle: str = Field(
        min_length=2,
        max_length=100,
    )

    description: str | None = None


class CategorieUpdate(BaseModel):
    libelle: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    description: str | None = None


class CategorieRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id_categorie: UUID
    libelle: str
    description: str | None
    created_at: datetime