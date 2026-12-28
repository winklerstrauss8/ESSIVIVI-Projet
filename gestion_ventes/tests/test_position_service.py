from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.db.base import Base
from app.models.position import PositionAgent
from app.models.stock import StockAgent
from app.services import position_service as service


# L'agent proche sans stock est ignoré
def test_agent_le_plus_proche_avec_stock():
    proche, loin, produit = uuid4(), uuid4(), uuid4()
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine, tables=[StockAgent.__table__, PositionAgent.__table__])
    with Session(engine, autoflush=False) as db:
        service.enregistrer(db, proche, 6.17, 1.23)
        service.enregistrer(db, loin, 6.13, 1.22)
        db.add(StockAgent(id_agent=loin, id_produit=produit, quantite_totale=20))
        db.flush()
        assert service.agent_le_plus_proche(db, 6.17, 1.23, {produit: 10})[0] == loin
        assert service.agent_le_plus_proche(db, 6.17, 1.23, {produit: 50}) is None