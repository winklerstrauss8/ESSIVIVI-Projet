# Outil de test
import pytest
from sqlalchemy import Column, Integer, Table, create_engine, select
from sqlalchemy.orm import Session

# Code à tester
from app.db.base import Base
from app.models.stock import StockAgent, StockMagasin
from app.services import stock_service as service

# Versions minimales des tables des autres modules
for nom, cle in [("magasin", "id_magasin"), ("produit", "id_produit"),
                 ("agent_commercial", "user_id")]:
    # Ne pas redéfinir une table existante
    if nom not in Base.metadata.tables:
        Table(nom, Base.metadata, Column(cle, Integer, primary_key=True))


# Base neuve pour chaque test
@pytest.fixture
def db():
    # SQLite en mémoire
    engine = create_engine("sqlite://")
    # Créer uniquement les tables de stock
    Base.metadata.create_all(
        engine, tables=[StockMagasin.__table__, StockAgent.__table__]
    )
    with Session(engine, autoflush=False) as session:
        # Stock de départ : 100 unités au magasin 1
        session.add(StockMagasin(id_magasin=1, id_produit=1, quantite_totale=100))
        session.commit()
        yield session


# Lit l'unique stock agent
def stock_agent(db):
    return db.scalars(select(StockAgent)).one()


# Transfert, réservation, livraison partielle puis retour
def test_cycle_complet(db):
    service.transferer_quantites(db, 1, 1, {1: 40})
    service.reserver(db, 1, {1: 30})
    service.consommer(db, 1, {1: 30}, {1: 25})
    service.reintegrer(db, 1, {1: 5})
    # 40 - 25 + 5 = 20
    assert stock_agent(db).quantite_totale == 20
    assert stock_agent(db).quantite_reservee == 0


# On ne transfère pas plus que le stock du magasin
def test_transfert_refuse_si_stock_insuffisant(db):
    with pytest.raises(service.StockError):
        service.transferer_quantites(db, 1, 1, {1: 101})


# On ne réserve pas plus que le disponible
def test_reservation_refusee_au_dela_du_disponible(db):
    service.transferer_quantites(db, 1, 1, {1: 10})
    service.reserver(db, 1, {1: 8})
    # Il ne reste que 2 unités disponibles
    with pytest.raises(service.StockError):
        service.reserver(db, 1, {1: 3})