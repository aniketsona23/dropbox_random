from authlib.integrations.base_client import OAuthError
from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.sessions import SessionMiddleware

from dropbox.auth_util import oauth
from dropbox.config import Settings
from dropbox.database import DBSession
from dropbox.services.user import authenticate_google_user

app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key=Settings.SESSION_SECRET_KEY)


@app.get("/")
def greet():
    print("hello")
    return {"message": "Welcome to ankybox !"}


@app.get("/auth/google/login")
async def google_login(request: Request):
    redirect_uri = "http://localhost:8000/auth/google/callback"

    return await oauth.google.authorize_redirect(request, redirect_uri)


@app.get("/auth/google/callback")
async def google_callback(request: Request):
    try:
        token = await oauth.google.authorize_access_token(request)

        user = token.get("userinfo")

        if not user:
            raise HTTPException(status_code=401, detail="Authentication failed")

        user_id = await run_in_threadpool(authenticate_google_user, user)
        request.session.clear()

        request.session["user_id"] = user_id

        return {"message": "Login Successful"}

    except OAuthError as err:
        print("Error authentication :", err)
        raise HTTPException(
            status_code=401, detail="Google authentication failed"
        ) from err

    except ValueError as err:
        raise HTTPException(
            status_code=401, detail="Invalid Google user information"
        ) from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database operation failed"
        ) from err


@app.get("/auth/me")
async def get_me(request: Request):
    user = request.session.get("user_id")

    if not user:
        raise HTTPException(status_code=401, detail="Not Authenticated")

    return user


@app.post("/auth/logout")
async def logout(request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        return {"message": "Not Authenticated"}

    request.session.clear()

    return {"message": "Logged out successfully"}


@app.get("/health/db")
def db_health(db: DBSession):
    try:
        result = db.execute(text("SELECT 1")).scalar()
        return {"database": "Connected !", "result": result}
    except SQLAlchemyError as e:
        print("Unable to connect to db :", e)
        raise HTTPException(status_code=503, detail="Database Unavailable")
