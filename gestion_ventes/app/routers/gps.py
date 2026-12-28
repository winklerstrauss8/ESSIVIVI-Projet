# Tâches asynchrones
import asyncio
# Identifiants universels
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.db.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.dependencies.magasin import gestionnaire_connecte, verifier_acces_agent
from app.models.agent_commercial import AgentCommercial
from app.models.gestionnaire import Gestionnaire
from app.models.position import PositionAgent
from app.models.suivi import AccesSuivi
from app.models.user import User, UserRole
from app.schemas.position import AgentProche, PositionIn, PositionOut, RechercheAgent
from app.services import diffusion, position_service, suivi_service

router = APIRouter(prefix="/api/v1/gps", tags=["gps"])
# Seuls les agents passent
agent_connecte = require_roles(UserRole.AGENT)


# L'agent envoie sa propre position
@router.put("/agents/{id_agent}/position", response_model=PositionOut)
def mettre_a_jour(id_agent: UUID, data: PositionIn, taches: BackgroundTasks,
                  db: Session = Depends(get_db), user: User = Depends(agent_connecte)):
    if user.user_id != id_agent:
        raise HTTPException(403, "Vous ne pouvez envoyer que votre position.")
    position = position_service.enregistrer(db, id_agent, data.latitude, data.longitude)
    db.commit()
    message = PositionOut.model_validate(position).model_dump(mode="json")
    # Diffusion après la réponse
    taches.add_task(diffusion.publier, id_agent, message)
    return position


# Consulter la position d'un agent
@router.get("/agents/{id_agent}/position", response_model=PositionOut)
def consulter(id_agent: UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    verifier_acces_agent(db, user, id_agent)
    position = db.get(PositionAgent, id_agent)
    if position is None:
        raise HTTPException(404, "Position inconnue")
    return position


# Agent le plus proche parmi ceux de son magasin
@router.post("/agent-proche", response_model=AgentProche)
def chercher(data: RechercheAgent, db: Session = Depends(get_db),
             gerant: Gestionnaire = Depends(gestionnaire_connecte)):
    lignes = {l.id_produit: l.quantite for l in data.lignes}
    # Exclure les agents des autres magasins
    requete = select(AgentCommercial.user_id).where(AgentCommercial.id_magasin != gerant.id_magasin)
    exclus = set(db.scalars(requete))
    resultat = position_service.agent_le_plus_proche(db, data.latitude, data.longitude, lignes, exclus)
    if resultat is None:
        raise HTTPException(404, "Aucun agent disponible")
    return AgentProche(id_agent=resultat[0], distance_km=round(resultat[1], 2))


# L'agent de la livraison signale son arrivée
@router.post("/commandes/{id_commande}/arrivee")
def arrivee(id_commande: UUID, taches: BackgroundTasks, db: Session = Depends(get_db),
            user: User = Depends(agent_connecte)):
    acces = db.get(AccesSuivi, id_commande)
    if acces is None:
        raise HTTPException(404, "Aucune livraison en cours")
    if acces.id_agent != user.user_id:
        raise HTTPException(403, "Cette livraison n'est pas la vôtre.")
    message = {"type": "arrivee", "id_commande": str(id_commande)}
    taches.add_task(diffusion.publier, acces.id_agent, message)
    return message


# Vérifie le jeton puis libère la base
def _autorise(db: Session, id_agent: UUID, jeton: str) -> bool:
    autorise = suivi_service.est_autorise(db, id_agent, jeton)
    db.rollback()
    return autorise


# Commande liée au jeton
def _commande(db: Session, jeton: str) -> str:
    commande = str(suivi_service.commande_du_jeton(db, jeton))
    db.rollback()
    return commande


# Suivi en temps réel réservé au porteur du jeton
@router.websocket("/agents/{id_agent}/suivi")
async def suivre(websocket: WebSocket, id_agent: UUID, jeton: str = "", db: Session = Depends(get_db)):
    if not await run_in_threadpool(_autorise, db, id_agent, jeton):
        await websocket.close(code=1008)
        return
    commande = await run_in_threadpool(_commande, db, jeton)
    async with diffusion.abonnement(id_agent) as suivant:
        await websocket.accept()

        # Transmet les messages tant que l'accès est valide
        async def envoyer():
            while True:
                message = await suivant()
                if not await run_in_threadpool(_autorise, db, id_agent, jeton):
                    await websocket.close(code=1008)
                    return
                # L'arrivée ne concerne que sa commande
                if message.get("type") == "arrivee" and message["id_commande"] != commande:
                    continue
                await websocket.send_json(message)

        # Détecte la déconnexion
        async def ecouter():
            while True:
                await websocket.receive_text()

        taches = {asyncio.create_task(envoyer()), asyncio.create_task(ecouter())}
        _, restantes = await asyncio.wait(taches, return_when=asyncio.FIRST_COMPLETED)
        for tache in restantes:
            tache.cancel()
        await asyncio.gather(*taches, return_exceptions=True)