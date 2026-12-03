from uuid import UUID

from sqlalchemy.orm import Session

from dropbox.schemas.explorer import ExplorerResponse
from dropbox.services.file import list_files
from dropbox.services.folder import get_breadcrumbs, get_folder, list_folders


def get_directory_contents(
    db: Session, owner_id: UUID, folder_id: UUID | None = None
) -> ExplorerResponse:

    current_folder = None

    if folder_id is not None:
        current_folder = get_folder(db=db, folder_id=folder_id, owner_id=owner_id)

    breadcrumbs = get_breadcrumbs(db=db, owner_id=owner_id, folder_id=folder_id)
    folders = list_folders(db=db, owner_id=owner_id, parent_id=folder_id)
    files = list_files(db=db, owner_id=owner_id, folder_id=folder_id)

    return ExplorerResponse(
        current_folder=current_folder,
        breadcrumbs=breadcrumbs,
        folders=folders,
        files=files,
    )
