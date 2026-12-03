from uuid import UUID

from pydantic import BaseModel, ConfigDict

from dropbox.schemas.file import FileResponse
from dropbox.schemas.folder import FolderResponse


class BreadCrumbResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class ExplorerResponse(BaseModel):
    current_folder: FolderResponse | None
    breadcrumbs: list[BreadCrumbResponse]
    folders: list[FolderResponse]
    files: list[FileResponse]
