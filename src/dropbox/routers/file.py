from logging import getLogger
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.routers.exceptions import FilePhysicalNotFound
from dropbox.schemas.file import FileResponse as DownloadResponse
from dropbox.services.exceptions import FolderNotFoundError
from dropbox.services.file import get_file, upload_file
from dropbox.storage import local_storage
from dropbox.storage.exceptions import FileTooLargeError

logger = getLogger(__name__)

file_router = APIRouter(prefix="/files", tags=["Files"])


@file_router.post("/upload", response_model=DownloadResponse, status_code=201)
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


@file_router.get("/download")
def download(user: CurrentUser, db: DBSession, file_id: Annotated[UUID, Form()]):
    try:
        file = get_file(db=db, file_id=file_id, owner_id=user.id)

        file_path = local_storage.get_path(file.storage_key)
        if not file_path:
            raise FilePhysicalNotFound

        return FileResponse(
            path=file_path.resolve(),
            filename=file.name,
            media_type=file.mime_type,
            content_disposition_type="attachment",
        )

    except FileNotFoundError as err:
        raise HTTPException(status_code=404, detail="File metdata not found") from err

    except FilePhysicalNotFound as err:
        raise HTTPException(
            status_code=404, detail="File physically not found"
        ) from err

    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Database operations failed"
        ) from err
