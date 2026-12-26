# Type des dates
from datetime import datetime

# Validation des données
from pydantic import BaseModel, ConfigDict, Field

# Réutilise la ligne {id_produit, quantite}
from app.schemas.transfert import LigneTransfert


# Coordonnées reçues
class PositionIn(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


# Position renvoyée
class PositionOut(PositionIn):
    model_config = ConfigDict(from_attributes=True)
    id_agent: int
    date_maj: datetime


# Point de livraison et produits demandés
class RechercheAgent(PositionIn):
    lignes: list[LigneTransfert] = Field(min_length=1)


# Agent trouvé
class AgentProche(BaseModel):
    id_agent: int
    distance_km: float