# Session de base de données
from sqlalchemy.orm import Session

# Modèles, schéma et service de stock
from app.models.transfert import DetailTransfert, TransfertStock
from app.schemas.transfert import TransfertCreate
from app.services import stock_service


# Crée le transfert et déplace le stock en une seule transaction
def creer_transfert(db: Session, data: TransfertCreate) -> TransfertStock:
    # Dictionnaire {produit: quantité}
    lignes = {l.id_produit: l.quantite for l in data.lignes}
    # Refuser un produit répété
    if len(lignes) != len(data.lignes):
        raise stock_service.StockError("Un produit figure deux fois.")
    try:
        stock_service.transferer_quantites(db, data.id_magasin, data.id_agent, lignes)
        transfert = TransfertStock(
            id_magasin=data.id_magasin,
            id_gestionnaire=data.id_gestionnaire,
            id_agent=data.id_agent,
            details=[DetailTransfert(id_produit=p, quantite_transferee=q) for p, q in lignes.items()],
        )
        db.add(transfert)
        # Validation unique : stock et historique ensemble
        db.commit()
    except Exception:
        # Tout annuler en cas d'erreur
        db.rollback()
        raise
    return transfert