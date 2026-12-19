from datetime import UTC, datetime
from logging import getLogger
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from dropbox.models import File
from dropbox.services.deletion import get_subtree_folders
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
