# Validation des données
from pydantic import BaseModel, ConfigDict, Field


# Stock renvoyé par l'API
class StockOut(BaseModel):
    # Autorise la lecture depuis un objet SQLAlchemy
    model_config = ConfigDict(from_attributes=True)
    id_produit: int
    quantite_totale: int
    quantite_reservee: int
    quantite_disponible: int


# Données d'un approvisionnement
class Approvisionnement(BaseModel):
    # Valeurs strictement positives
    id_produit: int = Field(gt=0)
    quantite: int = Field(gt=0)