from fastapi import APIRouter, FastAPI
from starlette.middleware.sessions import SessionMiddleware

from dropbox.config import Settings
from dropbox.logging_config import setup_logging
from dropbox.routers import auth_router, health_router

setup_logging()

app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key=Settings.SESSION_SECRET_KEY)
api_router = APIRouter(prefix="/api")

api_router.include_router(health_router)
api_router.include_router(auth_router)

app.include_router(api_router)
