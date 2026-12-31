from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

# Imported for type hints only: a runtime import would be circular,
# because shop_category.py imports Shop.
if TYPE_CHECKING:
    from app.models.shop_category import ShopCategory


class Shop(SQLModel, table=True):
    __tablename__ = "shops"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: str | None = None
    shop_category_id: int = Field(foreign_key="shop_categories.id", ondelete="RESTRICT")
    owner_id: int = Field(foreign_key="users.id", ondelete="RESTRICT")
    address: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    pickup_enabled: bool = Field(default=True, nullable=False)
    delivery_enabled: bool = Field(default=False, nullable=False)
    delivery_radius_km: float | None = Field(default=None, ge=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), nullable=False)
    category: "ShopCategory" = Relationship(back_populates="shops")
