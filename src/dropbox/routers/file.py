from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError

from dropbox.database import DBSession
from dropbox.dependencies import CurrentUser
from dropbox.schemas.file import FileResponse
from dropbox.services.exceptions import FolderNotFoundError
from dropbox.services.file import upload_file
from dropbox.storage.exceptions import FileTooLargeError

file_router = APIRouter(prefix="/files", tags=["Files"])


@file_router.post("/upload", response_model=FileResponse, status_code=201)
def upload(
    file: Annotated[UploadFile, File()],
    user: CurrentUser,
    db: DBSession,
    folder_id: Annotated[UUID | None, Form()] = None,
):
    filename = file.filename

    if not filename or not filename.strip() or len(filename) > 256:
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
            source=file,
            folder_id=folder_id,
        )

    except FileTooLargeError:
        raise HTTPException(status_code=413, detail="File size too large")

    except FolderNotFoundError:
        raise HTTPException(status_code=404, detail="Folder not found")

    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Error while saving to database")

    except OSError:
        raise HTTPException(status_code=500, detail="Failed to save file")
