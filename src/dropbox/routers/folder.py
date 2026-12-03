from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.schemas.folder import FolderCreate, FolderResponse
from dropbox.services.exceptions import FolderAlreadyExists, FolderNotFoundError
from dropbox.services.folder import create_folder, get_folder, list_folders

folder_router = APIRouter(prefix="/folders", tags=["Folders"])


@folder_router.post("", response_model=FolderResponse, status_code=201)
def create(data: FolderCreate, user: CurrentUser, db: DBSession):
    try:
        return create_folder(
            db=db, owner_id=user.id, foldername=data.name, parent_id=data.parent_id
        )
    except FolderNotFoundError as err:
        raise HTTPException(status_code=404, detail="Parent folder not found") from err

    except FolderAlreadyExists as err:
        raise HTTPException(
            status_code=409, detail="Folder with same name exists"
        ) from err
    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation failed"
        ) from err


@folder_router.get("", response_model=list[FolderResponse])
def get_folders(db: DBSession, user: CurrentUser, parent_id: UUID | None = None):
    try:
        return list_folders(db=db, owner_id=user.id, parent_id=parent_id)

    except FolderNotFoundError as err:
        raise HTTPException(status_code=404, detail="Parent Folder not Found") from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation failed"
        ) from err


@folder_router.get("/{folder_id}", response_model=FolderResponse)
def retrieve(folder_id: UUID, db: DBSession, user: CurrentUser):
    try:
        return get_folder(db=db, folder_id=folder_id, owner_id=user.id)

    except FolderNotFoundError as err:
        raise HTTPException(status_code=404, detail="Folder not found") from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation failed"
        ) from err
