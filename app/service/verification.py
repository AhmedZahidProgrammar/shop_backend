"""Email verification codes: creating, checking and sending them."""

import html
import logging
import secrets
from datetime import UTC, datetime, timedelta

from sqlmodel import Session, col, select

from app.config import get_settings
from app.utils.mailer import EmailHelper
from app.models import EmailVerification, User
from app.security import hash_password, verify_password

logger = logging.getLogger(__name__)


def utc_now() -> datetime:
    """The current UTC time *without* a time zone attached.

    MySQL DATETIME columns store no time zone, so values read back from the
    database are "naive". Python can't compare naive and zone-aware times,
    so every time this module compares with the database is naive UTC too.
    """
    return datetime.now(UTC).replace(tzinfo=None)


class VerificationError(Exception):
    """A code was rejected. The router turns this into an HTTP error response."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


class VerificationService:
    """Static helpers for email verification, used by the auth router."""

    @staticmethod
    def create_code(session: Session, user: User) -> str:
        """Create a new code for `user`, store only its hash, and return the code.

        Older unused codes are deleted first, so only the newest code works.
        """
        assert user.id is not None
        settings = get_settings()

        old_codes = session.exec(
            select(EmailVerification).where(
                EmailVerification.user_id == user.id,
                col(EmailVerification.used_at).is_(None),
            )
        ).all()
        for old in old_codes:
            session.delete(old)

        # secrets, not random: random's numbers can be predicted.
        code = f"{secrets.randbelow(1_000_000):06d}"
        now = utc_now()
        session.add(
            EmailVerification(
                user_id=user.id,
                code_hash=hash_password(code),
                expires_at=now + timedelta(minutes=settings.verification_code_ttl_minutes),
                created_at=now,
            )
        )
        session.commit()
        return code

    @staticmethod
    def verify_code(session: Session, email: str, code: str) -> User:
        """Check `code` for `email`; on success mark the user verified and return them.

        Raises VerificationError when the code is wrong, expired, used up or
        has had too many wrong attempts.
        """
        settings = get_settings()
        user = session.exec(select(User).where(User.email == email)).first()
        if user is None:
            raise VerificationError(400, "Invalid or expired code")
        if user.email_verified_at is not None:
            # Refuse rather than return the user: the caller issues a login
            # token on success, so returning here without checking the code
            # would let anyone log in as a verified user with any 6 digits.
            raise VerificationError(409, "Email already verified. Please log in.")

        # with_for_update() locks this row until commit, so two requests guessing
        # at the same moment can't both slip past the attempts limit.
        verification = session.exec(
            select(EmailVerification)
            .where(
                EmailVerification.user_id == user.id,
                col(EmailVerification.used_at).is_(None),
            )
            .order_by(col(EmailVerification.created_at).desc())
            .with_for_update()
        ).first()

        if verification is None:
            raise VerificationError(400, "Invalid or expired code")
        if verification.expires_at <= utc_now():
            raise VerificationError(400, "Code expired. Request a new one.")
        if verification.attempts >= settings.verification_max_attempts:
            raise VerificationError(429, "Too many attempts. Request a new code.")

        if not verify_password(code, verification.code_hash):
            verification.attempts += 1
            session.commit()  # keep the count even though the request fails
            if verification.attempts >= settings.verification_max_attempts:
                raise VerificationError(429, "Too many attempts. Request a new code.")
            left = settings.verification_max_attempts - verification.attempts
            raise VerificationError(400, f"Invalid code. {left} attempt(s) left.")

        now = utc_now()
        verification.used_at = now
        user.email_verified_at = now
        session.commit()
        session.refresh(user)
        return user

    @staticmethod
    def can_resend(session: Session, user: User) -> bool:
        """True if the user's last code is older than the resend cooldown."""
        settings = get_settings()
        last = session.exec(
            select(EmailVerification)
            .where(EmailVerification.user_id == user.id)
            .order_by(col(EmailVerification.created_at).desc())
        ).first()
        if last is None:
            return True
        cooldown = timedelta(seconds=settings.verification_resend_cooldown_seconds)
        return utc_now() - last.created_at >= cooldown

    @staticmethod
    def send_code_email(to: str, name: str, code: str) -> None:
        """Email the code. Runs as a background task, after the response is sent,
        so errors are logged here; there is no request left to report them to."""
        minutes = get_settings().verification_code_ttl_minutes
        # The name is user input: escape it for HTML, so a name like
        # "<a href=...>" shows as text instead of becoming a link in our email.
        safe_name = html.escape(name)
        try:
            EmailHelper.send_email(
                to=to,
                subject="Your verification code",
                text=(
                    f"Hi {name},\n\n"
                    f"Your verification code is {code}.\n"
                    f"It expires in {minutes} minutes.\n\n"
                    "If you didn't create an account, you can ignore this email."
                ),
                html=(
                    f"<p>Hi {safe_name},</p>"
                    f"<p>Your verification code is <b style='font-size:20px'>{code}</b>.</p>"
                    f"<p>It expires in {minutes} minutes.</p>"
                    "<p>If you didn't create an account, you can ignore this email.</p>"
                ),
            )
        except Exception:
            logger.exception("Could not send verification email to %s", to)
