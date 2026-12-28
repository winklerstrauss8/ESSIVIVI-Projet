from uuid import UUID

from sqlalchemy.orm import Session

from app.models.transfert import DetailTransfert, TransfertStock
from app.schemas.transfert import TransfertCreate
from app.services import stock_service


# Stock et historique dans une seule transaction
def creer_transfert(db: Session, data: TransfertCreate, id_gestionnaire: UUID) -> TransfertStock:
    lignes = {l.id_produit: l.quantite for l in data.lignes}
    if len(lignes) != len(data.lignes):
        raise stock_service.StockError("Un produit figure deux fois.")
    try:
        stock_service.transferer_quantites(db, data.id_magasin, data.id_agent, lignes)
        transfert = TransfertStock(
            id_magasin=data.id_magasin, id_gestionnaire=id_gestionnaire, id_agent=data.id_agent,
            details=[DetailTransfert(id_produit=p, quantite_transferee=q) for p, q in lignes.items()])
        db.add(transfert)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return transfert