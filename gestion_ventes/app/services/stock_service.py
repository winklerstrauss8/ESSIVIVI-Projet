# Identifiants universels
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

# Modèles de stock
from app.models.stock import StockAgent, StockMagasin


# Erreur métier propre aux stocks
class StockError(Exception):
    pass


# Refuse une liste vide ou une quantité nulle ou négative
def _controler(lignes: dict[UUID, int]) -> None:
    if not lignes or any(q <= 0 for q in lignes.values()):
        raise StockError("Les quantités doivent être positives.")


# Lit les stocks concernés en les verrouillant jusqu'à la fin de la transaction
def _verrouiller(db: Session, modele, filtre, produits) -> dict:
    requete = (
        select(modele)
        .where(filtre, modele.id_produit.in_(produits))
        # Même ordre partout pour éviter les interblocages
        .order_by(modele.id_produit)
        # Verrou SELECT ... FOR UPDATE
        .with_for_update()
        # Recharge les valeurs à jour
        .execution_options(populate_existing=True)
    )
    # Résultat indexé par produit
    return {stock.id_produit: stock for stock in db.scalars(requete)}


# Raccourci pour les stocks d'un agent
def _stocks_agent(db: Session, id_agent: UUID, lignes) -> dict:
    return _verrouiller(db, StockAgent, StockAgent.id_agent == id_agent, lignes)


# Réserve du stock lors de l'affectation d'une commande
def reserver(db: Session, id_agent: UUID, lignes: dict[UUID, int]) -> None:
    _controler(lignes)
    stocks = _stocks_agent(db, id_agent, lignes)
    # Tout vérifier avant de modifier
    for p, q in lignes.items():
        if p not in stocks or stocks[p].quantite_disponible < q:
            raise StockError(f"Stock insuffisant pour le produit {p}.")
    # Appliquer la réservation
    for p, q in lignes.items():
        stocks[p].quantite_reservee += q
    # Envoie les changements sans les valider
    db.flush()


# Annule une réservation (réaffectation ou annulation)
def liberer(db: Session, id_agent: UUID, lignes: dict[UUID, int]) -> None:
    _controler(lignes)
    stocks = _stocks_agent(db, id_agent, lignes)
    # On ne libère pas plus que ce qui est réservé
    for p, q in lignes.items():
        if p not in stocks or stocks[p].quantite_reservee < q:
            raise StockError(f"Réservation insuffisante pour le produit {p}.")
    # Retirer la réservation
    for p, q in lignes.items():
        stocks[p].quantite_reservee -= q
    db.flush()


# Clôture une livraison, totale ou partielle
def consommer(
    db: Session, id_agent: UUID, commandees: dict[UUID, int], livrees: dict[UUID, int]
) -> None:
    _controler(commandees)
    # Tout produit livré doit avoir été commandé
    if not set(livrees) <= set(commandees):
        raise StockError("Un produit livré n'a pas été commandé.")
    stocks = _stocks_agent(db, id_agent, commandees)
    # Vérifier les quantités livrées et réservées
    for p, q in commandees.items():
        if not 0 <= livrees.get(p, 0) <= q:
            raise StockError(f"Quantité livrée invalide pour le produit {p}.")
        if p not in stocks or stocks[p].quantite_reservee < q:
            raise StockError(f"Réservation insuffisante pour le produit {p}.")
    for p, q in commandees.items():
        # Seul le livré quitte le stock
        stocks[p].quantite_totale -= livrees.get(p, 0)
        # Toute la réservation est levée
        stocks[p].quantite_reservee -= q
    db.flush()


# Remet en stock les retours réutilisables
def reintegrer(db: Session, id_agent: UUID, lignes: dict[UUID, int]) -> None:
    _controler(lignes)
    stocks = _stocks_agent(db, id_agent, lignes)
    # L'agent doit déjà connaître ces produits
    if set(lignes) - set(stocks):
        raise StockError("Produit absent du stock de l'agent.")
    for p, q in lignes.items():
        stocks[p].quantite_totale += q
    db.flush()


# Déplace des quantités d'un magasin vers un agent
def transferer_quantites(
    db: Session, id_magasin: UUID, id_agent: UUID, lignes: dict[UUID, int]
) -> None:
    _controler(lignes)
    # Verrouiller le stock du magasin
    source = _verrouiller(
        db, StockMagasin, StockMagasin.id_magasin == id_magasin, lignes
    )
    # Vérifier la disponibilité au magasin
    for p, q in lignes.items():
        if p not in source or source[p].quantite_disponible < q:
            raise StockError(f"Stock magasin insuffisant pour le produit {p}.")
    # Verrouiller le stock de l'agent
    cible = _stocks_agent(db, id_agent, lignes)
    for p, q in lignes.items():
        # Créer la ligne si l'agent n'a pas encore ce produit
        if p not in cible:
            cible[p] = StockAgent(
                id_agent=id_agent, id_produit=p,
                quantite_totale=0, quantite_reservee=0,
            )
            db.add(cible[p])
        # Sortie du magasin
        source[p].quantite_totale -= q
        # Entrée chez l'agent
        cible[p].quantite_totale += q
    db.flush()



# Ajoute de la marchandise dans un magasin
def approvisionner(db: Session, id_magasin: UUID, id_produit: UUID, quantite: int) -> None:
    _controler({id_produit: quantite})
    stocks = _verrouiller(db, StockMagasin, StockMagasin.id_magasin == id_magasin, [id_produit])
    # Créer la ligne si le produit est nouveau dans ce magasin
    if id_produit not in stocks:
        stocks[id_produit] = StockMagasin(
            id_magasin=id_magasin, id_produit=id_produit,
            quantite_totale=0, quantite_reservee=0,
        )
        db.add(stocks[id_produit])
    stocks[id_produit].quantite_totale += quantite
    db.flush()