from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.auth import router as auth_router
from app.routers.categories import router as categories_router
from app.routers.magasins import router as magasins_router
from app.routers.produits import router as produits_router
from app.routers.utilisateurs import router as utilisateurs_router
from app.routers.commandes import router as commandes_router
from app.routers.affectations import router as affectations_router
from app.routers.stocks import router as stocks_router
from app.routers.transferts import router as transferts_router
from app.routers.gps import router as gps_router
from app.routers.comptes import router as comptes_router

app = FastAPI(
    title="ESSIVIVI - Gestion des ventes",
    version="1.0.0",
)

# Autorise le site web local à appeler l'API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(utilisateurs_router)
app.include_router(magasins_router)
app.include_router(categories_router)
app.include_router(produits_router)
app.include_router(affectations_router)
app.include_router(commandes_router)
app.include_router(stocks_router)
app.include_router(transferts_router)
app.include_router(gps_router)
app.include_router(comptes_router)


@app.get("/")
def accueil():
    return {
        "message": "API ESSIVIVI opérationnelle",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
    }