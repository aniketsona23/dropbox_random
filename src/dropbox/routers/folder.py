from uuid import UUID

from fastapi import APIRouter, HTTPException, Response
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.schemas.common import MoveRequest, RenameRequest
from dropbox.schemas.folder import FolderCreate, FolderResponse
from dropbox.services.deletion import delete_folder
from dropbox.services.exceptions import (
    FolderAlreadyExists,
    FolderCycleError,
    FolderNotFoundError,
    InvalidFolderMove,
)
from dropbox.services.folder import (
    create_folder,
    get_folder,
    list_folders,
    move_folder,
    rename_folder,
)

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


@folder_router.patch("/{folder_id}/rename", response_model=FolderResponse)
def rename(folder_id: UUID, data: RenameRequest, user: CurrentUser, db: DBSession):

    try:
        return rename_folder(
            db=db, owner_id=user.id, folder_id=folder_id, new_name=data.name
        )

    except FolderAlreadyExists as err:
        raise HTTPException(
            status_code=409, detail="Folder name already exists"
        ) from err

    except FolderNotFoundError as err:
        raise HTTPException(status_code=404, detail="Folder not found") from err

    except ValueError as err:
        raise HTTPException(status_code=400, detail="Invalid name") from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation failed"
        ) from err


@folder_router.patch("/{folder_id}/move", response_model=FolderResponse)
def move(folder_id: UUID, data: MoveRequest, user: CurrentUser, db: DBSession):
    try:
        return move_folder(
            db=db, owner_id=user.id, folder_id=folder_id, dest_id=data.destination_id
        )
    except FolderAlreadyExists as err:
        raise HTTPException(
            status_code=409,
            detail="Folder Already exists at destination with same name",
        ) from err

    except FolderNotFoundError as err:
        raise HTTPException(
            status_code=404, detail="Folder not found in database"
        ) from err

    except InvalidFolderMove as err:
        raise HTTPException(
            status_code=409, detail="Folder cannot be moved to subdirectories"
        ) from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation Failed"
        ) from err

    except FolderCycleError as err:
        raise HTTPException(status_code=500, detail="Invalid folder hierarchy") from err


@folder_router.delete("/{folder_id}", response_class=Response, status_code=204)
def delete(folder_id: UUID, user: CurrentUser, db: DBSession):
    try:
        delete_folder(db=db, folder_id=folder_id, owner_id=user.id)
    except FolderNotFoundError as err:
        raise HTTPException(
            status_code=404, detail="Folder not found in database"
        ) from err
    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation Failed"
        ) from err
    except FolderCycleError as err:
        raise HTTPException(status_code=500, detail="Invalid folder hierarchy") from err
