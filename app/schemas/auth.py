from typing import Literal

from pydantic import BaseModel

from app.schemas.users import UserPublic


class AuthToken(BaseModel):
    """A logged-in session: the access token plus the user it belongs to.

    Send the token on later requests in the header
    `Authorization: Bearer <access_token>`.
    """

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int  # seconds until the token expires
    user: UserPublic
