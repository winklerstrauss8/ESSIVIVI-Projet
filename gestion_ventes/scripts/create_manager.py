from getpass import getpass

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.gestionnaire import Gestionnaire
from app.models.magasin import Magasin
from app.models.user import User, UserRole


def main() -> None:
    print("Création du gestionnaire initial ESSIVIVI")

    nom = input("Nom du gestionnaire : ").strip()
    email = input("E-mail du gestionnaire : ").strip().lower()
    password = getpass("Mot de passe : ")

    nom_magasin = input("Nom du magasin : ").strip()
    adresse = input("Adresse du magasin : ").strip()
    telephone = input("Téléphone du magasin : ").strip()

    db = SessionLocal()

    try:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user is not None:
            raise ValueError(
                "Un utilisateur avec cet e-mail existe déjà."
            )

        magasin = Magasin(
            nom_magasin=nom_magasin,
            adresse=adresse,
            telephone=telephone or None,
        )

        db.add(magasin)
        db.flush()

        user = User(
            nom=nom,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.GESTIONNAIRE,
            is_active=True,
        )

        db.add(user)
        db.flush()

        gestionnaire = Gestionnaire(
            user_id=user.user_id,
            id_magasin=magasin.id_magasin,
        )

        db.add(gestionnaire)
        db.commit()

        print("Gestionnaire créé avec succès.")
        print(f"User ID : {user.user_id}")
        print(f"Magasin ID : {magasin.id_magasin}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()