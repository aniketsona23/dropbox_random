from fastapi import APIRouter, FastAPI
from starlette.middleware.sessions import SessionMiddleware

from dropbox.config import settings
from dropbox.logging_config import setup_logging
from dropbox.routers import (
    auth_router,
    explorer_router,
    file_router,
    folder_router,
    health_router,
    trash_router,
)

setup_logging()

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG, version="1.0.0")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SESSION_SECRET_KEY.get_secret_value(),
    max_age=settings.SESSION_MAX_AGE,
    same_site=settings.SESSION_SAME_SITE,
    https_only=settings.SESSION_COOKIE_SECURE,
    session_cookie=settings.SESSION_COOKIE_NAME,
)
api_router = APIRouter(prefix="/api")

api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(file_router)
api_router.include_router(folder_router)
api_router.include_router(explorer_router)
api_router.include_router(trash_router)

app.include_router(api_router)
