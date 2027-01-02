from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.database import SessionDep
from app.models import User
from app.schemas.error_response import ErrorResponse
from app.schemas.success_response import SuccessResponse
from app.schemas.users import UserCreate, UserPublic
from app.security import hash_password

router = APIRouter(prefix="/auth", tags=["auth"])

EMAIL_TAKEN = "Email already registered"


@router.post(
    "/signup",
    response_model=SuccessResponse[UserPublic],
    status_code=status.HTTP_201_CREATED,
    # Documents the error bodies for /docs and API clients. The bodies themselves
    # are built by the HTTPException handler in main.py, in the ErrorResponse shape.
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponse,
            "description": EMAIL_TAKEN,
            "content": {
                "application/json": {
                    "example": {"message": EMAIL_TAKEN, "status_code": 409}
                }
            },
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": ErrorResponse,
            "description": "Unexpected server error",
            "content": {
                "application/json": {
                    "example": {"message": "Internal server error", "status_code": 500}
                }
            },
        },
    },
)
def signup(data: UserCreate, session: SessionDep) -> SuccessResponse[UserPublic]:
    """Create a user account."""
    # Friendly check first, so the common case gets a clear error.
    existing = session.exec(select(User).where(User.email == data.email)).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=EMAIL_TAKEN,
        )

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
            status_code=status.HTTP_409_CONFLICT,
            detail=EMAIL_TAKEN,
        ) from None
    session.refresh(user)
    return SuccessResponse(
        message="User created",
        status_code=status.HTTP_201_CREATED,
        # UserPublic copies only the public fields, so hashed_password is left out.
        data=UserPublic.model_validate(user),
    )
