# Outils FastAPI
from fastapi import APIRouter, Depends, HTTPException
# Base de données
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.transfert import TransfertStock
from app.schemas.transfert import TransfertCreate, TransfertOut
from app.services import stock_service, transfert_service

# Toutes les routes commencent par /transferts
router = APIRouter(prefix="/transferts", tags=["transferts"])


# Créer un transfert
@router.post("", response_model=TransfertOut, status_code=201)
def creer(data: TransfertCreate, db: Session = Depends(get_db)):
    try:
        return transfert_service.creer_transfert(db, data)
    except stock_service.StockError as erreur:
        raise HTTPException(409, str(erreur))


# Historique des transferts
@router.get("", response_model=list[TransfertOut])
def lister(db: Session = Depends(get_db)):
    return db.scalars(select(TransfertStock).order_by(TransfertStock.id_transfert)).all()