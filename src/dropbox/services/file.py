from logging import getLogger
from typing import BinaryIO
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from dropbox.models import File, Folder
from dropbox.services.exceptions import FileMetadataNotFound, FolderNotFoundError
from dropbox.storage import local_storage

logger = getLogger(__name__)


def upload_file(
    db: Session,
    owner_id: UUID,
    filename: str,
    mime_type: str,
    source: BinaryIO,
    folder_id: UUID | None = None,
) -> File:
    if folder_id is not None:
        folder = db.scalar(
            select(Folder).where(Folder.id == folder_id, Folder.owner_id == owner_id)
        )

        if folder is None:
            raise FolderNotFoundError("Folder not Found")

    storage_key = str(uuid4())

    size = local_storage.save(storage_key, source)

    try:
        file = File(
            owner_id=owner_id,
            folder_id=folder_id,
            name=filename,
            storage_key=storage_key,
            mime_type=mime_type,
            size=size,
        )

        db.add(file)
        db.commit()

    except Exception:
        db.rollback()
        local_storage.delete(storage_key)
        raise

    db.refresh(file)
    logger.info("File uploaded successfully")
    return file


def get_file(db: Session, file_id: UUID, owner_id: UUID) -> File:
    file = db.scalar(select(File).where(File.id == file_id, File.owner_id == owner_id))

    if file is None:
        raise FileMetadataNotFound()    

    logger.debug("File metadata found")

    return file
