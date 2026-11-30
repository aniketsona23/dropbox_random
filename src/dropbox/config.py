import os

from dotenv import load_dotenv

load_dotenv()

class Settings:
    API_BASE = os.getenv("API_BASE_URL","http://localhost:8000/api")
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
    SESSION_SECRET_KEY=  os.getenv("SESSION_SECRET_KEY")
    DATABASE_URL  = os.getenv("DATABASE_URL")


if not all([Settings.GOOGLE_CLIENT_ID,Settings.GOOGLE_CLIENT_SECRET,Settings.DATABASE_URL,Settings.SESSION_SECRET_KEY]):
    raise ValueError("All config variables not found !")