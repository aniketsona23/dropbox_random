from logging import getLogger
from typing import BinaryIO
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from dropbox.models import File
from dropbox.services.exceptions import FileAlreadyExists, FileMetadataNotFound
from dropbox.services.folder import get_folder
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
        get_folder(db=db, folder_id=folder_id, owner_id=owner_id)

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
    file = db.scalar(
        select(File).where(
            File.id == file_id, File.owner_id == owner_id, File.deleted_at.is_not(None)
        )
    )

    if file is None:
        raise FileMetadataNotFound()

    logger.debug("File metadata found")

    return file


def list_files(
    db: Session, owner_id: UUID, folder_id: UUID | None = None
) -> list[File]:
    if folder_id is not None:
        get_folder(db=db, folder_id=folder_id, owner_id=owner_id)

    statement = (
        select(File)
        .where(
            File.owner_id == owner_id,
            File.folder_id == folder_id,
            File.deleted_at.is_not(None),
        )
        .order_by(File.name)
    )

    return list(db.scalars(statement).all())


def rename_file(db: Session, owner_id: UUID, file_id: UUID, new_name: str) -> File:
    does_exists = None
    try:
        file = get_file(db=db, file_id=file_id, owner_id=owner_id)
        if file.name == new_name:
            return file

        does_exists = db.scalar(
            select(File.name).where(
                File.owner_id == owner_id,
                File.folder_id == file.folder_id,
                File.name == new_name,
                File.id != file.id,
                File.deleted_at.is_not(None),
            )
        )

        if does_exists:
            raise FileAlreadyExists()

        file.name = new_name
        db.commit()

    except Exception:
        if does_exists:
            logger.warning("Same filename already exists")
        db.rollback()
        raise

    db.refresh(file)

    return file


def move_file(db: Session, owner_id: UUID, file_id: UUID, dest_id: UUID | None) -> File:
    does_exists = None
    try:
        file = get_file(db=db, file_id=file_id, owner_id=owner_id)

        if dest_id is not None:
            get_folder(db=db, folder_id=dest_id, owner_id=owner_id)

        if file.folder_id == dest_id:
            return file

        does_exists = db.scalar(
            select(File.name).where(
                File.owner_id == owner_id,
                File.folder_id == dest_id,
                File.name == file.name,
                File.id != file.id,
                File.deleted_at.is_not(None),
            )
        )

        if does_exists:
            raise FileAlreadyExists("File with same name exists at destination")

        file.folder_id = dest_id
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(file)

    return file


def delete_file(db: Session, owner_id: UUID, file_id: UUID) -> None:

    file = get_file(db, file_id, owner_id)

    storage_key = file.storage_key

    try:
        db.delete(file)
        db.commit()
    except Exception:
        db.rollback()
        raise

    try:
        local_storage.delete(storage_key)

    except OSError:
        logger.exception("Failed to clean up storage key : %s", storage_key)

    logger.info("File metadata removed successfully!")
