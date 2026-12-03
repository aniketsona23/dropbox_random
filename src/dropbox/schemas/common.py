from pydantic import BaseModel, Field, field_validator
from sqlalchemy import UUID

from dropbox.schemas.validators import validate_resource_name


class RenameRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return validate_resource_name(value)


class MoveRequest(BaseModel):
    destination_id: UUID | None
