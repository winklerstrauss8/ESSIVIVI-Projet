from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_magasins_requires_authentication():
    response = client.get(
        "/api/v1/magasins/",
    )

    assert response.status_code == 401


def test_categories_requires_authentication():
    response = client.get(
        "/api/v1/categories/",
    )

    assert response.status_code == 401


def test_produits_requires_authentication():
    response = client.get(
        "/api/v1/produits/",
    )

    assert response.status_code == 401