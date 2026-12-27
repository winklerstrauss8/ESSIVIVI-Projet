from uuid import UUID

from pydantic import BaseModel


class AffectationMagasinCreate(BaseModel):
    user_id: UUID
    id_magasin: UUID


class AffectationMagasinRead(BaseModel):
    user_id: UUID
    id_magasin: UUID
    role: str