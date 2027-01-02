from fastapi import APIRouter, status
from sqlmodel import select

from app.database import SessionDep
from app.models import ShopCategory
from app.schemas.success_response import SuccessResponse

router = APIRouter(prefix="/shop-categories", tags=["shop categories"])


@router.get("", response_model=SuccessResponse[list[ShopCategory]])
def get_shop_categories(session: SessionDep) -> SuccessResponse[list[ShopCategory]]:
    """List all shop categories, sorted by name."""
    categories = session.exec(select(ShopCategory).order_by(ShopCategory.name)).all()
    return SuccessResponse(
        message="Shop categories retrieved successfully",
        status_code=status.HTTP_200_OK,
        data=list(categories),
    )
