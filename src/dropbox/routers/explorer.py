from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.schemas.explorer import ExplorerResponse
from dropbox.services.exceptions import FolderCycleError, FolderNotFoundError
from dropbox.services.explorer import get_directory_contents

explorer_router = APIRouter(prefix="/explorer", tags=["Explorer"])


@explorer_router.get("", response_model=ExplorerResponse)
def explore(db: DBSession, user: CurrentUser, folder_id: UUID | None = None):
    try:
        return get_directory_contents(db=db, owner_id=user.id, folder_id=folder_id)

    except FolderNotFoundError as err:
        raise HTTPException(status_code=404, detail="Current folder not found") from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation Failed"
        ) from err

    except FolderCycleError as err:
        raise HTTPException(
            status_code=500, detail="Circular dependency in folders path"
        ) from err
