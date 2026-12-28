import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


# Dernière position d'un agent
class PositionAgent(Base):
    __tablename__ = "position_agent"
    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_latitude"),
        CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_longitude"),
    )

    id_agent: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("agent_commercial.user_id"), primary_key=True)
    latitude: Mapped[float]
    longitude: Mapped[float]
    date_maj: Mapped[datetime] = mapped_column(DateTime(timezone=True))