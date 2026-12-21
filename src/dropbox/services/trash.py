from datetime import UTC, datetime
from logging import getLogger
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from dropbox.models import File
from dropbox.models.folders import Folder
from dropbox.schemas.trash import TrashResponse
from dropbox.services.deletion import get_subtree_folders
from dropbox.services.exceptions import FileMetadataNotFound, FolderNotFoundError
from dropbox.services.file import get_file

logger = getLogger(__name__)


def trash_file(db: Session, owner_id: UUID, file_id: UUID) -> None:
    file = get_file(db=db, file_id=file_id, owner_id=owner_id)
    try:
        file.deleted_at = datetime.now(UTC)
        file.trash_batch_id = uuid4()
        db.commit()
    except Exception:
        db.rollback()
        raise

    logger.info("File moved to trash successfully.")


def trash_folder(db: Session, owner_id: UUID, folder_id: UUID) -> None:

    folders = get_subtree_folders(db=db, folder_id=folder_id, owner_id=owner_id)
    folder_ids = [folder.id for folder in folders]
    files: list[File] = list(
        db.scalars(
            select(File).where(
                File.owner_id == owner_id,
                File.folder_id.in_(folder_ids),
                File.deleted_at.is_(None),
            )
        ).all()
    )

    trash_batch_id = uuid4()
    trash_time = datetime.now(UTC)

    try:
        for file in files:
            file.deleted_at = trash_time
            file.trash_batch_id = trash_batch_id

        for folder in folders:
            folder.deleted_at = trash_time
            folder.trash_batch_id = trash_batch_id

        db.commit()

    except Exception:
        logger.exception("Folder deletion failed: %s", folder_id)
        db.rollback()
        raise

    logger.info("Folder moved to trash successfully")


def list_trash(db: Session, owner_id: UUID) -> TrashResponse:
    deleted_folders = list(
        db.scalars(
            select(Folder)
            .where(Folder.owner_id == owner_id, Folder.deleted_at.is_not(None))
            .order_by(Folder.deleted_at.desc())
        ).all()
    )
    deleted_folder_map: dict[UUID, Folder] = {
        folder.id: folder for folder in deleted_folders
    }

    deleted_files = list(
        db.scalars(
            select(File)
            .where(File.owner_id == owner_id, File.deleted_at.is_not(None))
            .order_by(File.deleted_at.desc())
        ).all()
    )

    to_return_files = []
    to_return_folders = []

    for file in deleted_files:
        parent_folder = deleted_folder_map.get(file.folder_id)
        if (
            parent_folder is not None
            and parent_folder.trash_batch_id == file.trash_batch_id
        ):
            continue

        to_return_files.append(file)

    for del_fold in deleted_folders:
        parent_folder = deleted_folder_map.get(del_fold.parent_id)

        if (
            parent_folder is not None
            and parent_folder.trash_batch_id == del_fold.trash_batch_id
        ):
            continue

        to_return_folders.append(del_fold)

    return TrashResponse(files=to_return_files, folders=to_return_folders)


def get_trashed_file(db: Session, file_id: UUID, owner_id: UUID) -> File:

    file = db.scalar(
        select(File).where(
            File.id == file_id, File.owner_id == owner_id, File.deleted_at.is_not(None)
        )
    )

    if file is None:
        raise FileMetadataNotFound()

    return file


def get_trashed_folder(db: Session, folder_id: UUID, owner_id: UUID) -> Folder:
    folder = db.scalar(
        select(Folder).where(
            Folder.id == folder_id,
            Folder.owner_id == owner_id,
            Folder.deleted_at.is_not(None),
        )
    )

    if folder is None:
        raise FolderNotFoundError()

    return folder
