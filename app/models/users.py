from datetime import UTC, datetime

from sqlalchemy.dialects.mysql import DATETIME
from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    # Store emails lowercased: normalise in the create schema/endpoint before saving.
    email: str = Field(index=True, max_length=100, unique=True)
    hashed_password: str = Field(max_length=255)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=DATETIME(fsp=6)
    )
