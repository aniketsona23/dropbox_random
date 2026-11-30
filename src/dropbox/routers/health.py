
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession

health_router = APIRouter(
    prefix="/health",
    tags=["API_Health"]
)

@health_router.get("/")
def greet():
    print("hello")
    return {"message": "Welcome to ankybox !"}


@health_router.get("/db")
def db_health(db: DBSession):
    try:
        result = db.execute(text("SELECT 1")).scalar()
        return {"database": "Connected !", "result": result}
    except SQLAlchemyError as e:
        print("Unable to connect to db :", e)
        raise HTTPException(status_code=503, detail="Database Unavailable")
