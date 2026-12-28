# Identifiants universels
from uuid import UUID
# Date actuelle et calculs trigonométriques
from datetime import datetime, timedelta, timezone
from math import asin, cos, radians, sin, sqrt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.position import PositionAgent
from app.models.stock import StockAgent


# Distance en km (formule de haversine)
def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    # 6371 km : rayon moyen de la Terre
    return 2 * 6371 * asin(sqrt(a))


# Crée ou remplace la position d'un agent
def enregistrer(db: Session, id_agent: UUID, latitude: float, longitude: float) -> PositionAgent:
    position = db.get(PositionAgent, id_agent)
    if position is None:
        position = PositionAgent(id_agent=id_agent)
        db.add(position)
    position.latitude, position.longitude = latitude, longitude
    position.date_maj = datetime.now(timezone.utc)
    db.flush()
    return position


# Vérifie que l'agent possède tout le stock demandé
def _a_le_stock(db: Session, id_agent: UUID, lignes: dict[UUID, int]) -> bool:
    requete = select(StockAgent).where(StockAgent.id_agent == id_agent)
    disponibles = {s.id_produit: s.quantite_disponible for s in db.scalars(requete)}
    return all(disponibles.get(p, 0) >= q for p, q in lignes.items())


# Renvoie (id_agent, distance) ou None ; "exclus" sert à la réaffectation
def agent_le_plus_proche(db: Session, latitude: float, longitude: float,
                         lignes: dict[UUID, int], exclus: set[UUID] = frozenset()):
        # Seules les positions de moins de 10 minutes comptent
    limite = datetime.now(timezone.utc) - timedelta(minutes=10)
    requete = select(PositionAgent).where(PositionAgent.date_maj >= limite)
    # Distance de chaque agent, triée du plus proche au plus loin
    candidats = sorted(
        (distance_km(latitude, longitude, p.latitude, p.longitude), p.id_agent)
        for p in db.scalars(requete)
        if p.id_agent not in exclus
    )
    for distance, id_agent in candidats:
        if _a_le_stock(db, id_agent, lignes):
            return id_agent, distance
    return None