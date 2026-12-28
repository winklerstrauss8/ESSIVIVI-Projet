import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AgentCommercial(Base):
    __tablename__ = "agent_commercial"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "utilisateur.user_id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    id_magasin: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "magasin.id_magasin",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )