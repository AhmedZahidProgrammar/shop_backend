from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.users import UserPublic
from app.schemas.verification import NormalizedEmail


class LoginRequest(BaseModel):
    """Body for POST /auth/login: just the credentials, no name."""

    email: NormalizedEmail
    # No min_length: rules for *new* passwords belong to signup. Login only
    # checks whether this matches; max_length stops huge inputs being hashed.
    password: str = Field(min_length=1, max_length=128)


class AuthToken(BaseModel):
    """A logged-in session: the access token plus the user it belongs to.

    Send the token on later requests in the header
    `Authorization: Bearer <access_token>`.
    """

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int  # seconds until the token expires
    user: UserPublic
