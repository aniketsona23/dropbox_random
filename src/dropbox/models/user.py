from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import VARCHAR, DateTime, Text, Uuid, func
from sqlalchemy.orm import MappedColumn, mapped_column

from dropbox.database import Base


class User(Base):
    __tablename__ = "users"
    id: MappedColumn[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: MappedColumn[str] = mapped_column(VARCHAR(320), nullable=True)
    email: MappedColumn[str] = mapped_column(VARCHAR(320), nullable=False, unique=True)
    google_sub: MappedColumn[str] = mapped_column(
        VARCHAR(255), unique=True, nullable=False
    )
    picture: MappedColumn[str] = mapped_column(Text)
    created_at: MappedColumn[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: MappedColumn[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
