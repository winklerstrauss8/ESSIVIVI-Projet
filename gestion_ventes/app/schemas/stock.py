from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# Stock renvoyé
class StockOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_produit: UUID
    quantite_totale: int
    quantite_reservee: int
    quantite_disponible: int


# Approvisionnement reçu
class Approvisionnement(BaseModel):
    id_produit: UUID
    quantite: int = Field(gt=0)