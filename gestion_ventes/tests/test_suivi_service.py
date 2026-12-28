from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.db.base import Base
from app.models.suivi import AccesSuivi
from app.services import suivi_service as service


# L'accès n'existe que pendant la livraison
def test_acces_limite_a_la_livraison():
    commande, agent = uuid4(), uuid4()
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine, tables=[AccesSuivi.__table__])
    with Session(engine, autoflush=False) as db:
        jeton = service.ouvrir_suivi(db, commande, agent)
        assert service.est_autorise(db, agent, jeton)
        assert not service.est_autorise(db, agent, "faux")
        service.fermer_suivi(db, commande)
        assert not service.est_autorise(db, agent, jeton)