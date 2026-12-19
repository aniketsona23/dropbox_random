from logging import getLogger
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from dropbox.models import Folder
from dropbox.services.exceptions import (
    FolderAlreadyExists,
    FolderCycleError,
    FolderNotFoundError,
    InvalidFolderMove,
)

logger = getLogger(__name__)


def create_folder(
    db: Session, owner_id: UUID, foldername: str, parent_id: UUID | None = None
) -> Folder:

    if parent_id is not None:
        get_folder(db=db, folder_id=parent_id, owner_id=owner_id)

    existing_folder = db.scalar(
        select(Folder).where(
            Folder.name == foldername,
            Folder.owner_id == owner_id,
            Folder.parent_id == parent_id,
            Folder.deleted_at.is_not(None),
        )
    )

    if existing_folder:
        raise FolderAlreadyExists("Folder with same name exists")

    try:
        folder = Folder(owner_id=owner_id, name=foldername, parent_id=parent_id)
        db.add(folder)
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(folder)

    logger.info("Created Folder Successfully")
    return folder


def get_folder(db: Session, folder_id: UUID, owner_id: UUID) -> Folder:
    folder = db.scalar(
        select(Folder).where(
            Folder.id == folder_id,
            Folder.owner_id == owner_id,
            Folder.deleted_at.is_not(None),
        )
    )

    if not folder:
        raise FolderNotFoundError("Folder not found")

    return folder


def list_folders(
    db: Session, owner_id: UUID, parent_id: UUID | None = None
) -> list[Folder]:
    if parent_id is not None:
        get_folder(db=db, folder_id=parent_id, owner_id=owner_id)

    statement = (
        select(Folder)
        .where(
            Folder.owner_id == owner_id,
            Folder.parent_id == parent_id,
            Folder.deleted_at.is_not(None),
        )
        .order_by(Folder.name)
    )
    return list(db.scalars(statement).all())


def get_breadcrumbs(
    db: Session, owner_id: UUID, folder_id: UUID | None = None
) -> list[Folder]:
    breadcrumbs: list[Folder] = []
    visited: set[UUID] = set()

    while folder_id is not None:
        if folder_id in visited:
            raise FolderCycleError("Circular dependency")

        visited.add(folder_id)
        folder = get_folder(db=db, owner_id=owner_id, folder_id=folder_id)
        breadcrumbs.append(folder)

        folder_id = folder.parent_id

    breadcrumbs.reverse()
    return breadcrumbs


def rename_folder(
    db: Session, owner_id: UUID, folder_id: UUID, new_name: str
) -> Folder:
    does_exists = None
    try:
        folder = get_folder(db=db, folder_id=folder_id, owner_id=owner_id)
        if folder.name == new_name:
            return folder

        does_exists = db.scalar(
            select(Folder.name).where(
                Folder.owner_id == owner_id,
                Folder.parent_id == folder.parent_id,
                Folder.name == new_name,
                Folder.id != folder.id,
                Folder.deleted_at.is_not(None),
            )
        )

        if does_exists:
            raise FolderAlreadyExists()

        folder.name = new_name
        db.commit()

    except Exception:
        if does_exists:
            logger.warning("Same folder already exists")
        db.rollback()

        raise

    db.refresh(folder)

    return folder


def move_folder(
    db: Session, owner_id: UUID, folder_id: UUID, dest_id: UUID | None
) -> Folder:
    does_exists = None
    try:
        folder = get_folder(db=db, folder_id=folder_id, owner_id=owner_id)
        if folder.parent_id == dest_id:
            return folder

        if dest_id is not None:
            ancestors = get_breadcrumbs(db=db, owner_id=owner_id, folder_id=dest_id)
            if any(ancestor.id == folder_id for ancestor in ancestors):
                raise InvalidFolderMove("Cannot move folder into it's subdirectories")

        does_exists = db.scalar(
            select(Folder.name).where(
                Folder.owner_id == owner_id,
                Folder.parent_id == dest_id,
                Folder.name == folder.name,
                Folder.id != folder.id,
                Folder.deleted_at.is_not(None),
            )
        )

        if does_exists:
            raise FolderAlreadyExists(
                "Folder with same name already exists at destination"
            )

        folder.parent_id = dest_id
        db.commit()

    except Exception:
        if does_exists:
            logger.warning("Same folder already exists")
        db.rollback()

        raise

    db.refresh(folder)

    return folder
