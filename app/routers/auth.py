from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.database import SessionDep
from app.models import User
from app.schemas.base_response import BaseResponse
from app.schemas.error_response import ErrorResponse
from app.schemas.success_response import SuccessResponse
from app.schemas.users import UserCreate, UserPublic
from app.schemas.verification import ResendVerificationRequest, VerifyEmailRequest
from app.security import hash_password
from app.service.verification import VerificationError, VerificationService

router = APIRouter(prefix="/auth", tags=["auth"])

EMAIL_TAKEN = "Email already registered"
RESEND_MESSAGE = (
    "If that account exists and isn't verified yet, a new code has been sent."
)


def error_doc(status_code: int, message: str) -> dict[str, Any]:
    """OpenAPI docs for one error response in the ErrorResponse shape.

    Only documentation: the real bodies come from the HTTPException handler in main.py.
    """
    return {
        "model": ErrorResponse,
        "description": message,
        "content": {
            "application/json": {
                "example": {"message": message, "status_code": status_code}
            }
        },
    }


SERVER_ERROR_DOC: dict[int | str, dict[str, Any]] = {
    500: error_doc(500, "Internal server error")
}


@router.post(
    "/signup",
    response_model=SuccessResponse[UserPublic],
    status_code=status.HTTP_201_CREATED,
    responses={409: error_doc(409, EMAIL_TAKEN), **SERVER_ERROR_DOC},
)
def signup(
    data: UserCreate, session: SessionDep, background_tasks: BackgroundTasks
) -> SuccessResponse[UserPublic]:
    """Create a user account and email them a verification code."""
    # Friendly check first, so the common case gets a clear error.
    existing = session.exec(select(User).where(User.email == data.email)).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=EMAIL_TAKEN)

    user = User(
        name=data.name,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        # Two signups with the same email at the same moment can both pass the
        # check above; the unique index on users.email stops the second one.
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=EMAIL_TAKEN
        ) from None
    session.refresh(user)

    code = VerificationService.create_code(session, user)
    # Runs after the response is sent, so signup doesn't wait for the mail server.
    background_tasks.add_task(
        VerificationService.send_code_email, user.email, user.name, code
    )

    return SuccessResponse(
        message="User created. Check your email for a verification code.",
        status_code=status.HTTP_201_CREATED,
        # UserPublic copies only the public fields, so hashed_password is left out.
        data=UserPublic.model_validate(user),
    )


@router.post(
    "/verify-email",
    response_model=SuccessResponse[UserPublic],
    responses={
        400: error_doc(400, "Invalid or expired code"),
        429: error_doc(429, "Too many attempts. Request a new code."),
        **SERVER_ERROR_DOC,
    },
)
def verify_email(
    data: VerifyEmailRequest, session: SessionDep
) -> SuccessResponse[UserPublic]:
    """Check the 6-digit code from the verification email."""
    try:
        user = VerificationService.verify_code(session, data.email, data.code)
    except VerificationError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message) from None

    return SuccessResponse(
        message="Email verified",
        status_code=status.HTTP_200_OK,
        data=UserPublic.model_validate(user),
    )


@router.post(
    "/resend-verification",
    response_model=BaseResponse,
    responses=SERVER_ERROR_DOC,
)
def resend_verification(
    data: ResendVerificationRequest,
    session: SessionDep,
    background_tasks: BackgroundTasks,
) -> BaseResponse:
    """Email a new code, at most once per cooldown period.

    Always gives the same answer, whether or not the account exists, is
    already verified, or is in the cooldown. Otherwise this endpoint would
    tell anyone which emails have accounts.
    """
    user = session.exec(select(User).where(User.email == data.email)).first()
    if (
        user is not None
        and user.email_verified_at is None
        and VerificationService.can_resend(session, user)
    ):
        code = VerificationService.create_code(session, user)
        background_tasks.add_task(
            VerificationService.send_code_email, user.email, user.name, code
        )

    return BaseResponse(message=RESEND_MESSAGE, status_code=status.HTTP_200_OK)
