from fastapi import APIRouter, status

from app.dependencies import CurrentUser
from app.schemas.success_response import SuccessResponse
from app.schemas.users import UserPublic

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=SuccessResponse[UserPublic])
def read_current_user(user: CurrentUser) -> SuccessResponse[UserPublic]:
    """Get the logged-in user. Requires `Authorization: Bearer <token>`."""
    return SuccessResponse(
        message="Current user",
        status_code=status.HTTP_200_OK,
        data=UserPublic.model_validate(user),
    )
