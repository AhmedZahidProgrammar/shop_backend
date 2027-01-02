from typing import Final


class Constants:
    """App-wide constant values. Use them on the class, e.g. Constants.EMAIL_TAKEN.

    Final tells the type checker these must never be reassigned
    (like `static const` in Dart).
    """

    EMAIL_TAKEN: Final = "Email already registered"
    RESEND_MESSAGE: Final = (
        "If that account exists and isn't verified yet, a new code has been sent."
    )
    INVALID_CREDENTIALS: Final = "Invalid email or password"
    EMAIL_NOT_VERIFIED: Final = "Email not verified. Check your email for a code."
