from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.models.produit import ProductStatus
from app.schemas.produit import ProduitCreate
from app.schemas.user import UserCreate


def test_user_create_schema():
    user = UserCreate(
        nom="Josiane BEDRA",
        email="josiane.schema@example.com",
        password="Test12345!",
    )

    assert user.nom == "Josiane BEDRA"
    assert user.email == "josiane.schema@example.com"


def test_user_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            nom="Josiane BEDRA",
            email="email-invalide",
            password="Test12345!",
        )


def test_product_create_schema():
    product = ProduitCreate(
        id_categorie=uuid4(),
        libelle="Boisson test",
        description="Produit de test",
        prix_unitaire=12.50,
        statut_produit=ProductStatus.DISPONIBLE,
    )

    assert product.libelle == "Boisson test"
    assert product.prix_unitaire == 12.50


def test_product_rejects_negative_price():
    with pytest.raises(ValidationError):
        ProduitCreate(
            id_categorie=uuid4(),
            libelle="Produit invalide",
            prix_unitaire=-5,
        )