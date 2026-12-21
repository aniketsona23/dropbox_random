from logging import getLogger
from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.schemas.file import FileResponse
from dropbox.schemas.folder import FolderResponse
from dropbox.schemas.trash import TrashResponse
from dropbox.services.exceptions import (
    FileAlreadyExists,
    FileMetadataNotFound,
    FolderAlreadyExists,
    FolderNotFoundError,
    InvalidRestoreOperation,
    ParentFolderTrashed,
)
from dropbox.services.trash import list_trash, restore_trash_file, restore_trash_folder

trash_router = APIRouter(prefix="/trash", tags=["Trash"])

logger = getLogger(__name__)


@trash_router.get("", response_model=TrashResponse)
def get_trash(user: CurrentUser, db: DBSession):
    try:
        return list_trash(db=db, owner_id=user.id)
    except SQLAlchemyError as err:
        logger.exception("Failed to retrieve trash")
        raise HTTPException(
            status_code=500, detail="Database operation failed"
        ) from err


@trash_router.get("/files/{file_id}/restore", response_model=FileResponse)
def restore_file_endpoint(file_id: UUID, db: DBSession, user: CurrentUser):
    try:
        return restore_trash_file(db=db, file_id=file_id, owner_id=user.id)

    except (FileMetadataNotFound, FolderNotFoundError) as err:
        raise HTTPException(
            status_code=404, detail="File or parent folder not found"
        ) from err

    except FileAlreadyExists as err:
        raise HTTPException(
            status_code=409,
            detail="File with same name already exists",
        ) from err

    except (ParentFolderTrashed, InvalidRestoreOperation) as err:
        raise HTTPException(
            status_code=409,
            detail=str(err),
        ) from err

    except SQLAlchemyError as err:
        logger.exception("File restoration failed")

        raise HTTPException(
            status_code=500,
            detail="Database operation failed",
        ) from err


@trash_router.get("/folder/{folder_id}/restore", response_model=FolderResponse)
def restore_folder_endpoint(folder_id: UUID, db: DBSession, user: CurrentUser):
    try:
        return restore_trash_folder(db=db, folder_id=folder_id, owner_id=user.id)

    except (FileMetadataNotFound, FolderNotFoundError) as err:
        raise HTTPException(
            status_code=404, detail="File or parent folder not found"
        ) from err

    except FolderAlreadyExists as err:
        raise HTTPException(
            status_code=409,
            detail="Folder with same name already exists",
        ) from err

    except (ParentFolderTrashed, InvalidRestoreOperation) as err:
        raise HTTPException(
            status_code=409,
            detail=str(err),
        ) from err

    except SQLAlchemyError as err:
        logger.exception("File restoration failed")

        raise HTTPException(
            status_code=500,
            detail="Database operation failed",
        ) from err
