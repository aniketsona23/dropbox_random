from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from dropbox.config import settings


class Base(DeclarativeBase):
    pass


engine = create_engine(settings.DATABASE_URL.get_secret_value(),pool_pre_ping=True,hide_parameters=True)
SessionLocal = sessionmaker(bind=engine,autoflush=True)

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

DBSession = Annotated[Session, Depends(get_db)]
