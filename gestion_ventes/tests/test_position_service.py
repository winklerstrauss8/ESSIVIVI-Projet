# Base de test
from sqlalchemy import Column, Integer, Table, create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.position import PositionAgent
from app.models.stock import StockAgent
from app.services import position_service as service

# Tables provisoires des autres modules
for nom, cle in [("produit", "id_produit"), ("agent_commercial", "user_id"), ("magasin", "id_magasin")]:
    if nom not in Base.metadata.tables:
        Table(nom, Base.metadata, Column(cle, Integer, primary_key=True))


# L'agent proche sans stock est ignoré
def test_agent_le_plus_proche_avec_stock():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine, tables=[StockAgent.__table__, PositionAgent.__table__])
    with Session(engine, autoflush=False) as db:
        # Agent 1 : sur place, sans stock
        service.enregistrer(db, 1, 6.17, 1.23)
        # Agent 2 : plus loin, avec stock
        service.enregistrer(db, 2, 6.13, 1.22)
        db.add(StockAgent(id_agent=2, id_produit=1, quantite_totale=20))
        db.flush()
        assert service.agent_le_plus_proche(db, 6.17, 1.23, {1: 10})[0] == 2
        # Personne n'a 50 unités
        assert service.agent_le_plus_proche(db, 6.17, 1.23, {1: 50}) is None