from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.magasin import gestionnaire_connecte
from app.models.gestionnaire import Gestionnaire
from app.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.services.affectation_service import assign_agent
from app.services.user_service import create_user

router = APIRouter(prefix="/api/v1", tags=["Comptes"])


# Ancien et nouveau mot de passe
class ChangementMotDePasse(BaseModel):
    ancien: str = Field(min_length=8, max_length=128)
    nouveau: str = Field(min_length=8, max_length=128)


# Le gestionnaire crée un agent dans son magasin
@router.post("/agents", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def creer_agent(
    data: UserCreate,
    db: Session = Depends(get_db),
    gerant: Gestionnaire = Depends(gestionnaire_connecte),
):
    try:
        user = create_user(db, data)
        user.doit_changer_mot_de_passe = True
        assign_agent(db, user.user_id, gerant.id_magasin)
        db.commit()
    except ValueError as erreur:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, str(erreur)) from erreur
    db.refresh(user)
    return user


# L'utilisateur connecté choisit son mot de passe
@router.post("/auth/mot-de-passe", response_model=UserRead)
def changer_mot_de_passe(
    data: ChangementMotDePasse,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not verify_password(data.ancien, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Ancien mot de passe incorrect.")
    if data.ancien == data.nouveau:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Choisissez un mot de passe différent.")
    user.password_hash = hash_password(data.nouveau)
    user.doit_changer_mot_de_passe = False
    db.commit()
    db.refresh(user)
    return user