from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Double, String
from sqlalchemy.dialects.mysql import DATETIME
from sqlmodel import Field, Relationship, SQLModel

from app.utils.currency import Currency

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
    # DOUBLE (~15 significant digits) instead of FLOAT (~7), which is too imprecise for GPS.
    latitude: float | None = Field(default=None, ge=-90, le=90, sa_type=Double)
    longitude: float | None = Field(default=None, ge=-180, le=180, sa_type=Double)
    # ISO 4217 code, e.g. "PKR". All of this shop's item prices are in this currency.
    # Stored as VARCHAR(3), not a MySQL ENUM, so new currencies need no migration.
    currency: Currency = Field(sa_type=String(3))
    pickup_enabled: bool = Field(default=True, nullable=False)
    delivery_enabled: bool = Field(default=False, nullable=False)
    delivery_radius_km: float | None = Field(default=None, ge=0)
    # DATETIME(6) keeps microseconds; plain DATETIME rounds to whole seconds.
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=DATETIME(fsp=6)
    )
    category: "ShopCategory" = Relationship(back_populates="shops")
