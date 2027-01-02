from pwdlib import PasswordHash

# Argon2 with pwdlib's recommended settings. A hash is one-way: it can be
# checked against a password later, but the password can't be recovered from it.
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Return a salted Argon2 hash to store instead of the password."""
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Check a login password against a stored hash."""
    return password_hash.verify(password, hashed_password)
