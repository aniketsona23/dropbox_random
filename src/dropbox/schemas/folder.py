import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from dropbox.schemas.exceptions import InvalidFileName


class FolderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_id: uuid.UUID
    name: str
    parent_id: uuid.UUID | None

    created_at: datetime
    updated_at: datetime


class FolderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    parent_id: uuid.UUID | None = None

    @field_validator("name")
    @classmethod
    def validate_folder_name(cls, value: str):
        pattern = r"[^\x00.,\\/]+"
        if not value or not value.strip() or re.fullmatch(pattern, value):
            raise InvalidFileName()

        return value.strip()
