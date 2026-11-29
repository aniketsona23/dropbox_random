from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from dropbox.database import SessionLocal
from dropbox.models import User


def authenticate_google_user(google_user: dict) -> str:
    with SessionLocal() as db:
        user = get_or_create_google_user(db, google_user)
        return str(user.id)


def get_or_create_google_user(db: Session, google_user: dict) -> User:
    try:
        if google_user.get("email_verified") is not True:
            raise ValueError("Google email is not verified !")

        results = db.execute(select(User).where(User.google_sub == google_user["sub"]))
        user = results.scalar_one_or_none()

        if user is None:
            user = User(
                google_sub=google_user["sub"],
                name=google_user.get("name"),
                email=google_user["email"],
                picture=google_user.get("picture"),
            )
            db.add(user)

        else:
            user.name = google_user.get("name")
            user.email = google_user["email"]
            user.picture = google_user.get("picture")

        db.commit()
        db.refresh(user)

        return user
    except SQLAlchemyError as e:
        db.rollback()
        print("Error fetching user :", e)
        raise
