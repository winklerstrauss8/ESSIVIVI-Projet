from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


# Dernière position connue d'un agent (sans historique)
class PositionAgent(Base):
    __tablename__ = "position_agent"
    # Coordonnées dans les limites géographiques
    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_latitude"),
        CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_longitude"),
    )

    # Une seule ligne par agent
    id_agent: Mapped[int] = mapped_column(ForeignKey("agent_commercial.user_id"), primary_key=True)
    latitude: Mapped[float]
    longitude: Mapped[float]
    # Heure de la dernière mise à jour
    date_maj: Mapped[datetime] = mapped_column(DateTime(timezone=True))