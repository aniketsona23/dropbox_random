import logging

import httpx
from authlib.integrations.base_client import OAuthError
from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import SQLAlchemyError

from dropbox.auth_util import oauth
from dropbox.config import settings
from dropbox.dependencies import CurrentUser
from dropbox.schemas.user import UserResponse
from dropbox.services.user import authenticate_google_user

auth_router = APIRouter(prefix="/auth", tags=["Authentication"])

logger = logging.getLogger(__name__)


@auth_router.get("/google/login")
async def google_login(request: Request):
    redirect_uri = settings.API_BASE_URL.rstrip("/") + "/auth/google/callback"

    return await oauth.google.authorize_redirect(request, redirect_uri)


@auth_router.get("/google/callback")
async def google_callback(request: Request):
    try:
        token = await oauth.google.authorize_access_token(request)

        user = token.get("userinfo")

        if not user:
            logger.error("Google user information missing")
            raise HTTPException(status_code=401, detail="Authentication failed")

        user_id = await run_in_threadpool(authenticate_google_user, user)
        request.session.clear()

        request.session["user_id"] = user_id

        logger.info("Login Sucessful")

        return RedirectResponse(url=request.url_for("get_me"), status_code=303)

    except httpx.RequestError as err:
        logger.warning("Google OAuth request failed (%s)", type(err).__name__)
        raise HTTPException(
            status_code=503,
            detail="Google sign-in is temporarily unavailable. Start sign-in again.",
        ) from err

    except OAuthError as err:
        logger.warning("Google authentication failed")
        raise HTTPException(
            status_code=401, detail="Google authentication failed"
        ) from err

    except ValueError as err:
        logger.exception("Invalid Google user information")

        raise HTTPException(
            status_code=401, detail="Invalid Google user information"
        ) from err

    except SQLAlchemyError as err:
        logger.exception("Database operation failed")
        raise HTTPException(
            status_code=500, detail="Database operation failed"
        ) from err


@auth_router.get("/me", response_model=UserResponse)
async def get_me(user: CurrentUser):
    return user


@auth_router.post("/logout")
async def logout(request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        logger.warning("User not authenticated")
        return {"message": "Not Authenticated"}

    request.session.clear()
    logger.info("Logout successful")
    return {"message": "Logged out successfully"}
