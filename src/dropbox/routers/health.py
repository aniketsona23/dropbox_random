import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession

logger = logging.getLogger(__name__)


health_router = APIRouter(
    prefix="/health",
    tags=["API_Health"]
)

@health_router.get("/")
def greet():
    return {"message": "Welcome to ankybox !"}


@health_router.get("/db")
def db_health(db: DBSession):
    try:
        result = db.execute(text("SELECT 1")).scalar()
        return {"database": "Connected !", "result": result}
    except SQLAlchemyError as e:
        logger.exception("Unabled to connect to db")
        print("Unable to connect to db :", e)
        raise HTTPException(status_code=503, detail="Database Unavailable")
