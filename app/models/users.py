from datetime import UTC, datetime

from sqlalchemy.dialects.mysql import DATETIME
from sqlmodel import Field

from app.models.user_base import UserBase


class User(UserBase, table=True):
    """The users table: UserBase's name and email, plus the stored-only fields."""

    __tablename__ = "users"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    hashed_password: str = Field(max_length=255)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=DATETIME(fsp=6)
    )
    # NULL until the user enters a valid verification code; then the time (UTC)
    # they verified. A timestamp records *when*, which a true/false flag can't.
    email_verified_at: datetime | None = Field(default=None, sa_type=DATETIME(fsp=6))
