from fastapi import FastAPI

app = FastAPI(
    title="ESSIVIVI - Gestion des ventes",
    version="1.0.0",
)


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