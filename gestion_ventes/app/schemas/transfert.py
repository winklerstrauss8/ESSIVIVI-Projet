# Type des dates
from datetime import datetime

# Validation des données
from pydantic import BaseModel, ConfigDict, Field


# Ligne reçue
class LigneTransfert(BaseModel):
    id_produit: int = Field(gt=0)
    quantite: int = Field(gt=0)


# Demande de transfert
class TransfertCreate(BaseModel):
    id_magasin: int
    # Provisoire : viendra plus tard de l'utilisateur connecté
    id_gestionnaire: int
    id_agent: int
    # Au moins une ligne
    lignes: list[LigneTransfert] = Field(min_length=1)


# Ligne renvoyée
class DetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_produit: int
    quantite_transferee: int


# Transfert renvoyé
class TransfertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_transfert: int
    id_magasin: int
    id_gestionnaire: int
    id_agent: int
    date_transfert: datetime
    details: list[DetailOut]