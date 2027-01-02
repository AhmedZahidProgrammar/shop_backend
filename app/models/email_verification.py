from datetime import UTC, datetime

from sqlalchemy.dialects.mysql import DATETIME
from sqlmodel import CheckConstraint, Field, SQLModel


class EmailVerification(SQLModel, table=True):
    """One emailed verification code for one user.

    Only a hash of the code is stored, so a leaked database reveals no usable
    codes. A code is valid while used_at is NULL, expires_at is in the future
    and attempts is under the limit. All times are UTC.
    """

    __tablename__ = "email_verifications"  # pyright: ignore[reportAssignmentType]
    __table_args__ = (
        CheckConstraint("attempts >= 0", name="ck_email_verifications_attempts_non_negative"),
    )

    id: int | None = Field(default=None, primary_key=True)
    # CASCADE: deleting a user also deletes their verification codes.
    user_id: int = Field(foreign_key="users.id", index=True, ondelete="CASCADE")
    code_hash: str = Field(max_length=255)
    expires_at: datetime = Field(sa_type=DATETIME(fsp=6))
    # Wrong guesses so far; the code is refused once this reaches the limit.
    attempts: int = Field(default=0)
    # Set when the code is used successfully, so it can't be used twice.
    used_at: datetime | None = Field(default=None, sa_type=DATETIME(fsp=6))
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=DATETIME(fsp=6)
    )
