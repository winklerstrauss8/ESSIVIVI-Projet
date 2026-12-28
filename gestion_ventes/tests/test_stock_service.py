from uuid import uuid4

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

# Charge tous les vrais modèles
import app.models  # noqa: F401
from app.db.base import Base
from app.models.stock import StockAgent, StockMagasin
from app.services import stock_service as service

# Identifiants fictifs
MAGASIN, AGENT, PRODUIT = uuid4(), uuid4(), uuid4()


# Base neuve avec 100 unités au magasin
@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine, tables=[StockMagasin.__table__, StockAgent.__table__])
    with Session(engine, autoflush=False) as session:
        session.add(StockMagasin(id_magasin=MAGASIN, id_produit=PRODUIT, quantite_totale=100))
        session.commit()
        yield session


# Transfert, réservation, livraison partielle, retour
def test_cycle_complet(db):
    service.transferer_quantites(db, MAGASIN, AGENT, {PRODUIT: 40})
    service.reserver(db, AGENT, {PRODUIT: 30})
    service.consommer(db, AGENT, {PRODUIT: 30}, {PRODUIT: 25})
    service.reintegrer(db, AGENT, {PRODUIT: 5})
    stock = db.scalars(select(StockAgent)).one()
    assert (stock.quantite_totale, stock.quantite_reservee) == (20, 0)


# Pas plus que le stock du magasin
def test_transfert_refuse(db):
    with pytest.raises(service.StockError):
        service.transferer_quantites(db, MAGASIN, AGENT, {PRODUIT: 101})


# Pas plus que le disponible
def test_reservation_refusee(db):
    service.transferer_quantites(db, MAGASIN, AGENT, {PRODUIT: 10})
    service.reserver(db, AGENT, {PRODUIT: 8})
    with pytest.raises(service.StockError):
        service.reserver(db, AGENT, {PRODUIT: 3})