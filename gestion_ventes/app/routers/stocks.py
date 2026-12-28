from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.magasin import gestionnaire_connecte, verifier_acces_agent, verifier_magasin
from app.models.gestionnaire import Gestionnaire
from app.models.produit import Produit
from app.models.stock import StockAgent, StockMagasin
from app.models.user import User
from app.schemas.stock import Approvisionnement, StockOut
from app.services import stock_service

router = APIRouter(prefix="/api/v1/stocks", tags=["stocks"])


# Stock du magasin du gestionnaire
@router.get("/magasins/{id_magasin}", response_model=list[StockOut])
def stock_magasin(id_magasin: UUID, db: Session = Depends(get_db),
                  gerant: Gestionnaire = Depends(gestionnaire_connecte)):
    verifier_magasin(gerant, id_magasin)
    return db.scalars(select(StockMagasin).where(StockMagasin.id_magasin == id_magasin)).all()


# Stock d'un agent
@router.get("/agents/{id_agent}", response_model=list[StockOut])
def stock_agent(id_agent: UUID, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    verifier_acces_agent(db, user, id_agent)
    return db.scalars(select(StockAgent).where(StockAgent.id_agent == id_agent)).all()


# Entrée de marchandise
@router.post("/magasins/{id_magasin}/approvisionnement", response_model=list[StockOut])
def approvisionner(id_magasin: UUID, data: Approvisionnement, db: Session = Depends(get_db),
                   gerant: Gestionnaire = Depends(gestionnaire_connecte)):
    verifier_magasin(gerant, id_magasin)
    if db.get(Produit, data.id_produit) is None:
        raise HTTPException(404, "Produit introuvable.")
    try:
        stock_service.approvisionner(db, id_magasin, data.id_produit, data.quantite)
        db.commit()
    except stock_service.StockError as erreur:
        db.rollback()
        raise HTTPException(409, str(erreur))
    return db.scalars(select(StockMagasin).where(StockMagasin.id_magasin == id_magasin)).all()