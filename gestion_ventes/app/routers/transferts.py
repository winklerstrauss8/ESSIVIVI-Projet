from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.magasin import gestionnaire_connecte, verifier_magasin
from app.models.agent_commercial import AgentCommercial
from app.models.gestionnaire import Gestionnaire
from app.models.transfert import TransfertStock
from app.schemas.transfert import TransfertCreate, TransfertOut
from app.services import stock_service, transfert_service

router = APIRouter(prefix="/api/v1/transferts", tags=["transferts"])


# Nouveau transfert depuis son magasin
@router.post("", response_model=TransfertOut, status_code=201)
def creer(data: TransfertCreate, db: Session = Depends(get_db),
          gerant: Gestionnaire = Depends(gestionnaire_connecte)):
    verifier_magasin(gerant, data.id_magasin)
    agent = db.get(AgentCommercial, data.id_agent)
    # L'agent doit dépendre du même magasin
    if agent is None or agent.id_magasin != data.id_magasin:
        raise HTTPException(403, "Cet agent ne dépend pas de ce magasin.")
    try:
        return transfert_service.creer_transfert(db, data, gerant.user_id)
    except stock_service.StockError as erreur:
        raise HTTPException(409, str(erreur))


# Historique du magasin
@router.get("", response_model=list[TransfertOut])
def lister(db: Session = Depends(get_db), gerant: Gestionnaire = Depends(gestionnaire_connecte)):
    requete = select(TransfertStock).where(TransfertStock.id_magasin == gerant.id_magasin)
    return db.scalars(requete.order_by(TransfertStock.date_transfert)).all()