from datetime import datetime

from pydantic import field_validator
from sqlmodel import Field

from app.models.user_base import UserBase


class UserCreate(UserBase):
    """Signup request body: name and email from UserBase, plus the password.

    Not a table, so validation runs here (table models skip it).
    """

    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name must not be blank")
        return value

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        # Stored lowercase so "Ali@Mail.com" and "ali@mail.com" are one account.
        return value.strip().lower()


class UserPublic(UserBase):
    """What the API returns about a user. Never includes the password hash."""

    id: int
    created_at: datetime
    # null until the user verifies their email; the Flutter app can check this.
    email_verified_at: datetime | None = None
