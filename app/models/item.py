from datetime import UTC, datetime
from decimal import Decimal

from sqlmodel import Field, Relationship, SQLModel

from models.item_category import ItemCategory



class Item(SQLModel):
    __tablename__ = "items"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    shop_id: int = Field(foreign_key="shops.id", index=True)
    category_id: int = Field(foreign_key="item_categories.id", index=True)
    name: str = Field(index=True, max_length=100)
    description: str | None = Field(default=None)
    price: Decimal = Field(index=True, ge=0, max_digits=10, decimal_places=2)
    quantity: Decimal = Field(index=True, ge=0, max_digits=10, decimal_places=2)
    low_stock_threshold: int = Field(index=True, ge=0, default=5)
    is_active: bool = Field(default=True, index=True)
    updated_at: datetime = Field(default_factory= lambda: datetime.now(UTC), index=True)
    category: "ItemCategory" = Relationship(back_populates="items")