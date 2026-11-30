from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import VARCHAR, DateTime, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from dropbox.database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str | None] = mapped_column(VARCHAR(320), nullable=True)
    email: Mapped[str] = mapped_column(VARCHAR(320), nullable=False, unique=True)
    google_sub: Mapped[str] = mapped_column(VARCHAR(255), unique=True, nullable=False)
    picture: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
