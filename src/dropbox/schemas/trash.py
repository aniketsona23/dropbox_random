from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from dropbox.schemas.file import FileResponse
from dropbox.schemas.folder import FolderResponse


class TrashFileResponse(FileResponse):
    deleted_at: datetime
    trash_batch_id: UUID


class TrashFolderResponse(FolderResponse):
    deleted_at: datetime
    trash_batch_id: UUID


class TrashResponse(BaseModel):
    files: list[TrashFileResponse]
    folders: list[TrashFolderResponse]
