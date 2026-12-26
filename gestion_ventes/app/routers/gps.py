# Outils FastAPI
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.position import PositionAgent
from app.schemas.position import AgentProche, PositionIn, PositionOut, RechercheAgent
from app.services import position_service

router = APIRouter(prefix="/gps", tags=["gps"])


# Le téléphone de l'agent envoie sa position
@router.put("/agents/{id_agent}/position", response_model=PositionOut)
def mettre_a_jour(id_agent: int, data: PositionIn, db: Session = Depends(get_db)):
    position = position_service.enregistrer(db, id_agent, data.latitude, data.longitude)
    db.commit()
    return position


# Consulter la position d'un agent
@router.get("/agents/{id_agent}/position", response_model=PositionOut)
def consulter(id_agent: int, db: Session = Depends(get_db)):
    position = db.get(PositionAgent, id_agent)
    if position is None:
        raise HTTPException(404, "Position inconnue")
    return position


# Chercher l'agent le plus proche ayant le stock
@router.post("/agent-proche", response_model=AgentProche)
def chercher(data: RechercheAgent, db: Session = Depends(get_db)):
    lignes = {l.id_produit: l.quantite for l in data.lignes}
    resultat = position_service.agent_le_plus_proche(db, data.latitude, data.longitude, lignes)
    if resultat is None:
        raise HTTPException(404, "Aucun agent disponible")
    return AgentProche(id_agent=resultat[0], distance_km=round(resultat[1], 2))