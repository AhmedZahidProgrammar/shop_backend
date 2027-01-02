from typing import Annotated

from pydantic import AfterValidator, BaseModel, EmailStr, Field

# An email address, trimmed and lowercased, matching how signup stores emails.
NormalizedEmail = Annotated[EmailStr, AfterValidator(lambda v: v.strip().lower())]


class VerifyEmailRequest(BaseModel):
    """Body for POST /auth/verify-email."""

    email: NormalizedEmail
    code: str = Field(pattern=r"^\d{6}$", description="The 6-digit code from the email")


class ResendVerificationRequest(BaseModel):
    """Body for POST /auth/resend-verification."""

    email: NormalizedEmail
