"""Reusable FastAPI dependencies.

Add `user: CurrentUser` to any endpoint's parameters to require a valid JWT:
the endpoint only runs for a logged-in, verified user, who is passed in.
"""

from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database import SessionDep
from app.models import User
from app.security import decode_access_token
from app.utils.constants import Constants

# Reads the "Authorization: Bearer <token>" header. It also adds the
# "Authorize" button to /docs, where you can paste a token for testing.
# auto_error=False: a missing header gives None instead of FastAPI's default
# error, so we can answer with our own 401 message below.
bearer_scheme = HTTPBearer(
    auto_error=False,
    description="The access_token from /auth/verify-email or /auth/login.",
)


def _unauthorized(message: str) -> HTTPException:
    """A 401 response. The WWW-Authenticate header tells clients a Bearer token is expected."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    """Return the logged-in user, or stop the request with 401/403."""
    if credentials is None:
        raise _unauthorized("Not authenticated")

    try:
        claims = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Token expired. Please log in again.") from None
    except jwt.InvalidTokenError:
        raise _unauthorized("Invalid token") from None

    try:
        user_id = int(claims["sub"])
    except ValueError:
        raise _unauthorized("Invalid token") from None

    # The token can outlive the account, so check the user still exists.
    user = session.get(User, user_id)
    if user is None:
        raise _unauthorized("User no longer exists")
    if user.email_verified_at is None:
        # 403, not 401: we know who they are, they just aren't allowed in yet.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=Constants.EMAIL_NOT_VERIFIED
        )
    return user


# Shorthand for endpoint parameters: `def me(user: CurrentUser): ...`
CurrentUser = Annotated[User, Depends(get_current_user)]
