from logging import getLogger
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from dropbox.models.files import File
from dropbox.models.folders import Folder
from dropbox.services.exceptions import FolderCycleError
from dropbox.services.folder import get_folder, list_folders
from dropbox.storage import local_storage

logger = getLogger(__name__)


def get_subtree_folders(db: Session, folder_id: UUID, owner_id: UUID) -> list[Folder]:
    root = get_folder(db=db, folder_id=folder_id, owner_id=owner_id)

    folders: list[Folder] = []
    stack: list[Folder] = [root]
    visited: set[UUID] = set()

    while stack:
        current = stack.pop()
        if current.id in visited:
            raise FolderCycleError()

        visited.add(current.id)
        folders.append(current)

        contents = list_folders(db, owner_id, current.id)
        stack.extend(contents)

    return folders


def delete_folder(db: Session, folder_id: UUID, owner_id: UUID) -> None:

    folders = get_subtree_folders(db, folder_id, owner_id)
    folder_ids = [folder.id for folder in folders]
    files: list[File] = list(
        db.scalars(
            select(File).where(
                File.owner_id == owner_id,
                File.folder_id.in_(folder_ids),
                File.deleted_at.is_not(None),
            )
        ).all()
    )

    files_keys: list[str] = [file.storage_key for file in files]

    try:
        for file in files:
            db.delete(file)
        db.flush()

        for folder in reversed(folders):
            db.delete(folder)
            db.flush()

        db.commit()
    except Exception:
        db.rollback()
        raise

    for storage_key in files_keys:
        try:
            local_storage.delete(storage_key)
        except OSError:
            logger.exception("Failed to cleanup storage key : %s", storage_key)
