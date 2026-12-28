from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# Ligne reçue
class LigneTransfert(BaseModel):
    id_produit: UUID
    quantite: int = Field(gt=0)


# Demande : le gestionnaire vient de la connexion
class TransfertCreate(BaseModel):
    id_magasin: UUID
    id_agent: UUID
    lignes: list[LigneTransfert] = Field(min_length=1)


# Ligne renvoyée
class DetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_produit: UUID
    quantite_transferee: int


# Transfert renvoyé
class TransfertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_transfert: UUID
    id_magasin: UUID
    id_gestionnaire: UUID
    id_agent: UUID
    date_transfert: datetime
    details: list[DetailOut]