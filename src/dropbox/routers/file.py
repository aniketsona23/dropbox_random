from logging import getLogger
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse as DownloadResponse
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.routers.exceptions import FilePhysicalNotFound
from dropbox.schemas.common import MoveRequest, RenameRequest
from dropbox.schemas.file import FileResponse
from dropbox.services.exceptions import (
    FileAlreadyExists,
    FileMetadataNotFound,
    FolderNotFoundError,
)
from dropbox.services.file import (
    get_file,
    move_file,
    rename_file,
    upload_file,
)
from dropbox.services.trash import trash_file
from dropbox.storage import local_storage
from dropbox.storage.exceptions import FileTooLargeError

logger = getLogger(__name__)

file_router = APIRouter(prefix="/files", tags=["Files"])


@file_router.post("/upload", response_model=FileResponse, status_code=201)
def upload(
    file: Annotated[UploadFile, File()],
    user: CurrentUser,
    db: DBSession,
    folder_id: Annotated[UUID | None, Form()] = None,
):
    filename = file.filename

    if not filename or not filename.strip() or len(filename) > 255:
        raise HTTPException(status_code=400, detail="Invalid Filename")

    mime_type = file.content_type or "application/octet-stream"

    if len(mime_type) > 255:
        raise HTTPException(status_code=400, detail="Invalid cpntent type")
    try:
        return upload_file(
            db=db,
            owner_id=user.id,
            filename=filename,
            mime_type=mime_type,
            source=file.file,
            folder_id=folder_id,
        )

    except FileTooLargeError as err:
        logger.warning("Upload rejected: file size limit exceeded")
        raise HTTPException(status_code=413, detail="File size too large") from err

    except FolderNotFoundError as err:
        logger.warning("Upload rejected : Folder not found")
        raise HTTPException(status_code=404, detail="Folder not found") from err

    except SQLAlchemyError as err:
        logger.exception("Failed to save file Metdata")
        raise HTTPException(
            status_code=500, detail="Error while saving to database"
        ) from err

    except OSError as err:
        logger.exception("File storage operation failed")
        raise HTTPException(status_code=500, detail="Failed to save file") from err


@file_router.get("/{file_id}/download")
def download(file_id: UUID, user: CurrentUser, db: DBSession):
    try:
        file = get_file(db=db, file_id=file_id, owner_id=user.id)

        if not local_storage.exists(file.storage_key):
            raise FilePhysicalNotFound()

        file_path = local_storage.get_path(file.storage_key)
        return DownloadResponse(
            path=file_path.resolve(),
            filename=file.name,
            media_type="application/octet-stream",
            content_disposition_type="attachment",
        )

    except FileMetadataNotFound as err:
        logger.warning("File metadata not found")
        raise HTTPException(status_code=404, detail="File metadata not found") from err

    except FilePhysicalNotFound as err:
        logger.error("Physical file missing from storage")
        raise HTTPException(status_code=500, detail="File content unavailable") from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database operations failed"
        ) from err


@file_router.patch("/{file_id}/rename", response_model=FileResponse)
def rename(file_id: UUID, data: RenameRequest, user: CurrentUser, db: DBSession):

    try:
        return rename_file(db=db, owner_id=user.id, file_id=file_id, new_name=data.name)

    except FileAlreadyExists as err:
        raise HTTPException(status_code=409, detail="File name already exists") from err

    except FileMetadataNotFound as err:
        raise HTTPException(
            status_code=404, detail="File not found in database"
        ) from err

    except ValueError as err:
        raise HTTPException(status_code=400, detail="Invalid name") from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation failed"
        ) from err


@file_router.patch("/{file_id}/move", response_model=FileResponse)
def move(file_id: UUID, data: MoveRequest, user: CurrentUser, db: DBSession):
    try:
        return move_file(
            db=db, owner_id=user.id, file_id=file_id, dest_id=data.destination_id
        )
    except FileAlreadyExists as err:
        raise HTTPException(
            status_code=409, detail="File Already exists at destination with same name"
        ) from err

    except FileMetadataNotFound as err:
        raise HTTPException(
            status_code=404, detail="File not found in database"
        ) from err

    except FolderNotFoundError as err:
        raise HTTPException(
            status_code=404, detail="Destination folder not found"
        ) from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation Failed"
        ) from err


@file_router.delete("/{file_id}", status_code=204, response_class=Response)
def delete(file_id: UUID, user: CurrentUser, db: DBSession):
    try:
        trash_file(db, owner_id=user.id, file_id=file_id)

    except FileMetadataNotFound as err:
        raise HTTPException(
            status_code=404, detail="File not found in database"
        ) from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database Operation Failed"
        ) from err
