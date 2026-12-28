from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.commande import OrderStatus


class LigneCommandeCreate(BaseModel):
    id_produit: UUID
    quantite: int = Field(gt=0)


class CommandeCreate(BaseModel):
    lignes: list[LigneCommandeCreate] = Field(min_length=1)


class LigneCommandeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_ligne_commande: UUID
    id_commande: UUID
    id_produit: UUID
    quantite: int
    prix_unitaire: Decimal
    montant_ligne: Decimal


class CommandeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_commande: UUID
    client_id: UUID
    statut_commande: OrderStatus
    montant_total: Decimal
    created_at: datetime
    lignes: list[LigneCommandeRead]