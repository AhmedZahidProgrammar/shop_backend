from fastapi import APIRouter, status
from sqlmodel import col, select

from app.database import SessionDep
from app.models import ShopCategory
from app.schemas.success_response import SuccessResponse

router = APIRouter(prefix="/shop-categories", tags=["shop categories"])


@router.get("", response_model=SuccessResponse[list[ShopCategory]])
def get_shop_categories(session: SessionDep) -> SuccessResponse[list[ShopCategory]]:
    """List the active shop categories, in the order the app should show them."""
    categories = session.exec(
        select(ShopCategory)
        .where(col(ShopCategory.is_active).is_(True))
        .order_by(col(ShopCategory.sort_order), col(ShopCategory.name))
    ).all()
    return SuccessResponse(
        message="Shop categories retrieved successfully",
        status_code=status.HTTP_200_OK,
        data=list(categories),
    )
