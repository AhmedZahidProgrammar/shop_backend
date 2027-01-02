from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.config import get_settings

# Argon2 with pwdlib's recommended settings. A hash is one-way: it can be
# checked against a password later, but the password can't be recovered from it.
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Return a salted Argon2 hash to store instead of the password."""
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Check a login password against a stored hash."""
    return password_hash.verify(password, hashed_password)


def create_access_token(user_id: int) -> str:
    """Create a signed JWT that identifies `user_id` until it expires.

    The token is signed, not encrypted: anyone can read its contents, but no
    one can change them without the secret key. Never put secrets in it.
    """
    settings = get_settings()
    now = datetime.now(UTC)
    claims = {
        "sub": str(user_id),  # "subject": who the token is about (must be a string)
        "type": "access",
        "iat": now,  # issued at
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(
        claims,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict[str, Any]:
    """Check a token's signature and expiry and return its claims.

    Raises jwt.InvalidTokenError (or a subclass such as ExpiredSignatureError)
    if the token is invalid, expired or tampered with.
    """
    settings = get_settings()
    claims = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],  # never accept other algorithms
        options={"require": ["exp", "iat", "sub"]},
    )
    if claims.get("type") != "access":
        raise jwt.InvalidTokenError("Not an access token")
    return claims
