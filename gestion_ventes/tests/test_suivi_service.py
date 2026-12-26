from sqlalchemy import Column, Integer, Table, create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.suivi import AccesSuivi
from app.services import suivi_service as service

# Table provisoire des agents
if "agent_commercial" not in Base.metadata.tables:
    Table("agent_commercial", Base.metadata, Column("user_id", Integer, primary_key=True))


# L'accès n'existe que pendant la livraison
def test_acces_limite_a_la_livraison():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine, tables=[AccesSuivi.__table__])
    with Session(engine, autoflush=False) as db:
        jeton = service.ouvrir_suivi(db, 1, 1)
        assert service.est_autorise(db, 1, jeton)
        assert not service.est_autorise(db, 1, "faux")
        service.fermer_suivi(db, 1)
        assert not service.est_autorise(db, 1, jeton)