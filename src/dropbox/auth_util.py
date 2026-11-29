from authlib.integrations.starlette_client import OAuth

from dropbox.config import Settings

oauth = OAuth()

oauth.register(
    name="google",
    client_id=Settings.GOOGLE_CLIENT_ID,
    client_secret=Settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url=(
        "https://accounts.google.com/.well-known/openid-configuration"
    ),
    client_kwargs={
        "scope": "openid email profile"
    }
)