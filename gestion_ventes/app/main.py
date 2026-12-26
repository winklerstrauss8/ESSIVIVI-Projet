from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.utilisateurs import router as utilisateurs_router

app = FastAPI(
    title="ESSIVIVI - Gestion des ventes",
    version="1.0.0",
)


app.include_router(auth_router)
app.include_router(utilisateurs_router)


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