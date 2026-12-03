import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from dropbox.schemas.validators import validate_resource_name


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
    def validate_folder_name(cls, value: str) -> str:
        return validate_resource_name(value)
