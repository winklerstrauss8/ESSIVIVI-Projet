from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class MagasinCreate(BaseModel):
    nom_magasin: str = Field(
        min_length=2,
        max_length=150,
    )

    adresse: str = Field(
        min_length=2,
        max_length=255,
    )

    telephone: str | None = Field(
        default=None,
        max_length=30,
    )


class MagasinUpdate(BaseModel):
    nom_magasin: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    adresse: str | None = Field(
        default=None,
        min_length=2,
        max_length=255,
    )

    telephone: str | None = Field(
        default=None,
        max_length=30,
    )


class MagasinRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id_magasin: UUID
    nom_magasin: str
    adresse: str
    telephone: str | None
    created_at: datetime