# Outils FastAPI
from fastapi import APIRouter, Depends, HTTPException
# Base de données
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.stock import StockAgent, StockMagasin
from app.schemas.stock import Approvisionnement, StockOut
from app.services import stock_service

# Toutes les routes commencent par /stocks
router = APIRouter(prefix="/stocks", tags=["stocks"])


# Stock d'un magasin
@router.get("/magasins/{id_magasin}", response_model=list[StockOut])
def stock_magasin(id_magasin: int, db: Session = Depends(get_db)):
    return db.scalars(select(StockMagasin).where(StockMagasin.id_magasin == id_magasin)).all()


# Stock d'un agent
@router.get("/agents/{id_agent}", response_model=list[StockOut])
def stock_agent(id_agent: int, db: Session = Depends(get_db)):
    return db.scalars(select(StockAgent).where(StockAgent.id_agent == id_agent)).all()


# Entrée de marchandise au magasin
@router.post("/magasins/{id_magasin}/approvisionnement", response_model=list[StockOut])
def approvisionner(id_magasin: int, data: Approvisionnement, db: Session = Depends(get_db)):
    try:
        stock_service.approvisionner(db, id_magasin, data.id_produit, data.quantite)
        db.commit()
    except stock_service.StockError as erreur:
        db.rollback()
        raise HTTPException(409, str(erreur))
    # Renvoyer le stock à jour
    return stock_magasin(id_magasin, db)