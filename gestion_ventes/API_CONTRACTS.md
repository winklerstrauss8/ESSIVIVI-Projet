# Contrats API ESSIVIVI

Branche backend : `feature/membre-1-backend`

Base URL locale :

```text
http://127.0.0.1:8000
## Dépôts / ventes terrain — contrat à coordonner avec le membre 2

### Créer un dépôt
POST /api/v1/deposits

Le mobile envoie les identifiants et quantités, mais jamais le prix unitaire
ni le montant total : le serveur récupère les prix actifs et calcule les montants.

{
  "idempotency_key": "UUID généré par le mobile",
  "client_id": "UUID du client",
  "deposit_point_id": "UUID du point de dépôt",
  "captured_at": "2026-12-10T10:20:00Z",
  "position": {
    "latitude": 6.17,
    "longitude": 1.22,
    "accuracy_m": 12.5
  },
  "items": [
    {"product_id": "UUID du produit", "quantity": 4},
    {"product_id": "UUID d’un autre produit", "quantity": 2}
  ]
}

La réponse serveur comprend l'identifiant, le statut, la devise, le total calculé,
les lignes avec prix appliqué et le paiement créé. Les champs de prix ou de total
envoyés par le mobile ne doivent jamais être considérés comme fiables.

Statuts proposés dans le plan :
- Dépôt : ACCEPTED, CONFIRMED, CANCELLED, REJECTED
- Paiement : PENDING, CONFIRMED, FAILED, CANCELLED

Les statuts finaux et la devise doivent être confirmés avec l’équipe avant
l’intégration mobile.
## Commandes client

Toutes les routes exigent un JWT obtenu après la vérification OTP.

### Créer une commande

```http
POST /api/v1/commandes/
### Mise à jour du prix et historique

La modification de `prix_unitaire` passe par :

```http
PUT /api/v1/produits/{id_produit}