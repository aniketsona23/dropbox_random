import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, Request

from dropbox.database import DBSession
from dropbox.models.user import User


def get_current_user(request: Request, db: DBSession) -> User:
    user_id = request.session.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        user_id_uuid = uuid.UUID(user_id)
    except (ValueError, TypeError, AttributeError) as err:
        request.session.clear()
        raise HTTPException(
            status_code=401,
            detail="Invalid session"
        ) from err

    user = db.get(User, user_id_uuid)

    if user is None:
        raise HTTPException(status_code=401, detail="User doesn't exists")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
