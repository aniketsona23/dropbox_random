import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class FileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_id: uuid.UUID
    name: str
    folder_id: uuid.UUID | None
    size: int
    mime_type: str

    created_at: datetime
    updated_at: datetime
