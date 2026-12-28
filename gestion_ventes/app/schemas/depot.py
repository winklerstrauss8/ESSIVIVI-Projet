from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.depot import DepotStatus, PaymentStatus


class DepotPositionCreate(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_m: float = Field(gt=0)


class LigneDepotCreate(BaseModel):
    product_id: UUID
    quantity: int = Field(gt=0)


class DepotCreate(BaseModel):
    idempotency_key: UUID
    client_id: UUID
    deposit_point_id: UUID
    captured_at: datetime
    position: DepotPositionCreate
    items: list[LigneDepotCreate] = Field(min_length=1)


class LigneDepotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_produit: UUID
    quantite: int
    prix_unitaire: Decimal
    montant_ligne: Decimal


class PaiementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_paiement: UUID
    montant: Decimal
    statut_paiement: PaymentStatus


class DepotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_depot: UUID
    statut_depot: DepotStatus
    devise: str
    montant_total: Decimal
    server_received_at: datetime
    lignes: list[LigneDepotRead]
    paiements: list[PaiementRead]