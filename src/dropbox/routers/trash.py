from logging import getLogger

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.schemas.trash import TrashResponse
from dropbox.services.trash import list_trash

trash_router = APIRouter(prefix="/trash", tags=["Trash"])

logger= getLogger(__name__)

@trash_router.get("", response_model=TrashResponse)
def get_trash(user: CurrentUser, db: DBSession):
    try:
        return list_trash(db=db, owner_id=user.id)
    except SQLAlchemyError as err:
        logger.exception("Failed to retrieve trash")
        raise HTTPException(
            status_code=500, detail="Database operation failed"
        ) from err
