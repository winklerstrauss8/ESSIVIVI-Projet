from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_accueil():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "API ESSIVIVI opérationnelle",
        "version": "1.0.0",
    }


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
    }