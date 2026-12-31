from datetime import UTC, datetime

from app.models.shop_category import ShopCategory
from sqlmodel import SQLModel, Field, Relationship

class Shop(SQLModel, table=True):
    __tablename__ = "shops"

    id: int = Field(primary_key=True)
    name: str = Field(index=True)
    description: str = Field(default=None, nullable=True)
    shop_category_id: int = Field(foreign_key="shop_categories.id")
    owner_id: int = Field(foreign_key="users.id")
    address: str = Field(default=None, nullable=True)
    latitude: float = Field(default=None, nullable=True, ge=-90, le=90)
    longitude: float = Field(default=None, nullable=True, ge=-180, le=180)
    pickup_enabled: bool = Field(default=True, nullable=False)
    delivery_enabled: bool = Field(default=False, nullable=False)
    delivery_radius_km: float = Field(default=None, nullable=True, ge=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), nullable=False)
    category: "ShopCategory" = Relationship(back_populates="shops")

