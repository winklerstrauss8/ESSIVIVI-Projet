from app.models.agent_commercial import AgentCommercial
from app.models.categorie import Categorie
from app.models.gestionnaire import Gestionnaire
from app.models.magasin import Magasin
from app.models.otp import OtpCode
from app.models.produit import Produit
from app.models.user import User
from app.models.commande import Commande, LigneCommande, OrderStatus
from app.models.depot import (
    Depot,
    DepotStatus,
    LigneDepot,
    Paiement,
    PaymentStatus,
)
from app.models.historique_prix import HistoriquePrix

# Modèles du membre 3
from app.models.position import PositionAgent
from app.models.stock import StockAgent, StockMagasin
from app.models.suivi import AccesSuivi
from app.models.transfert import DetailTransfert, TransfertStock