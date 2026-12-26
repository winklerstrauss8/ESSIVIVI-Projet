# Tâches asynchrones, JSON et variables d'environnement
import asyncio
import json
import os
from collections import defaultdict
from contextlib import asynccontextmanager

# Client Redis asynchrone
import redis.asyncio as redis

# Sans REDIS_URL, tout reste en mémoire
REDIS_URL = os.getenv("REDIS_URL")
client = redis.from_url(REDIS_URL, decode_responses=True) if REDIS_URL else None
# Files d'attente locales par agent
abonnes: dict[int, set[asyncio.Queue]] = defaultdict(set)


# Publie une nouvelle position
async def publier(id_agent: int, message: dict) -> None:
    if client:
        await client.publish(f"position:{id_agent}", json.dumps(message))
        return
    for file in list(abonnes[id_agent]):
        file.put_nowait(message)


# Fournit une fonction qui attend le prochain message
@asynccontextmanager
async def abonnement(id_agent: int):
    if client is None:
        file = asyncio.Queue()
        abonnes[id_agent].add(file)
        try:
            yield file.get
        finally:
            abonnes[id_agent].discard(file)
        return
    canal = client.pubsub()
    await canal.subscribe(f"position:{id_agent}")

    # Lecture du canal Redis
    async def suivant() -> dict:
        while True:
            recu = await canal.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if recu:
                return json.loads(recu["data"])

    try:
        yield suivant
    finally:
        await canal.aclose()