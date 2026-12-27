# Tâches asynchrones et appels synchrones hors boucle
import asyncio
from starlette.concurrency import run_in_threadpool
from app.services import suivi_service
from app.models.suivi import AccesSuivi

# Outils FastAPI, dont les WebSockets et les tâches de fond
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.position import PositionAgent
from app.schemas.position import AgentProche, PositionIn, PositionOut, RechercheAgent
from app.services import diffusion, position_service

router = APIRouter(prefix="/gps", tags=["gps"])


# Reçoit la position puis prévient les abonnés
@router.put("/agents/{id_agent}/position", response_model=PositionOut)
def mettre_a_jour(id_agent: int, data: PositionIn, taches: BackgroundTasks,
                  db: Session = Depends(get_db)):
    position = position_service.enregistrer(db, id_agent, data.latitude, data.longitude)
    db.commit()
    message = PositionOut.model_validate(position).model_dump(mode="json")
    # Diffusion après la réponse HTTP
    taches.add_task(diffusion.publier, id_agent, message)
    return position


# Consulter la position d'un agent
@router.get("/agents/{id_agent}/position", response_model=PositionOut)
def consulter(id_agent: int, db: Session = Depends(get_db)):
    position = db.get(PositionAgent, id_agent)
    if position is None:
        raise HTTPException(404, "Position inconnue")
    return position


# Chercher l'agent le plus proche ayant le stock
@router.post("/agent-proche", response_model=AgentProche)
def chercher(data: RechercheAgent, db: Session = Depends(get_db)):
    lignes = {l.id_produit: l.quantite for l in data.lignes}
    resultat = position_service.agent_le_plus_proche(db, data.latitude, data.longitude, lignes)
    if resultat is None:
        raise HTTPException(404, "Aucun agent disponible")
    return AgentProche(id_agent=resultat[0], distance_km=round(resultat[1], 2))


# Vérifie le jeton puis libère la connexion à la base
def _autorise(db: Session, id_agent: int, jeton: str) -> bool:
    autorise = suivi_service.est_autorise(db, id_agent, jeton)
    db.rollback()
    return autorise


# Suivi en temps réel réservé au porteur du jeton
@router.websocket("/agents/{id_agent}/suivi")
async def suivre(websocket: WebSocket, id_agent: int, jeton: str = "",
                 db: Session = Depends(get_db)):
    # Refus par défaut
    if not await run_in_threadpool(_autorise, db, id_agent, jeton):
        await websocket.close(code=1008)
        return
    commande = await run_in_threadpool(_commande, db, jeton)
    async with diffusion.abonnement(id_agent) as suivant:
        await websocket.accept()

        # Transmet les positions tant que l'accès reste valide
        async def envoyer():
            while True:
                message = await suivant()
                if not await run_in_threadpool(_autorise, db, id_agent, jeton):
                    await websocket.close(code=1008)
                    return
                # L'arrivée ne concerne que le client de la commande
                if message.get("type") == "arrivee" and message["id_commande"] != commande:
                    continue
                await websocket.send_json(message)

        # Détecte la déconnexion du client
        async def ecouter():
            while True:
                await websocket.receive_text()

        taches = {asyncio.create_task(envoyer()), asyncio.create_task(ecouter())}
        # La première tâche terminée arrête l'autre
        _, restantes = await asyncio.wait(taches, return_when=asyncio.FIRST_COMPLETED)
        for tache in restantes:
            tache.cancel()
        await asyncio.gather(*taches, return_exceptions=True)



# Lit la commande du client puis libère la base
def _commande(db: Session, jeton: str):
    commande = suivi_service.commande_du_jeton(db, jeton)
    db.rollback()
    return commande


# L'agent signale son arrivée
@router.post("/commandes/{id_commande}/arrivee")
def arrivee(id_commande: int, taches: BackgroundTasks, db: Session = Depends(get_db)):
    acces = db.get(AccesSuivi, id_commande)
    if acces is None:
        raise HTTPException(404, "Aucune livraison en cours")
    message = {"type": "arrivee", "id_commande": id_commande}
    taches.add_task(diffusion.publier, acces.id_agent, message)
    return message