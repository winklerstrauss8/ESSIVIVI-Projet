from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.transfert import LigneTransfert


# Coordonnées reçues
class PositionIn(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


# Position renvoyée
class PositionOut(PositionIn):
    model_config = ConfigDict(from_attributes=True)
    id_agent: UUID
    date_maj: datetime


# Recherche d'un agent
class RechercheAgent(PositionIn):
    lignes: list[LigneTransfert] = Field(min_length=1)


# Agent trouvé
class AgentProche(BaseModel):
    id_agent: UUID
    distance_km: float