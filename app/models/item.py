from datetime import UTC, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy.dialects.mysql import DATETIME
from sqlmodel import CheckConstraint, Field, Relationship, SQLModel

# Imported for type hints only: a runtime import would be circular,
# because item_category.py imports Item.
if TYPE_CHECKING:
    from app.models.item_category import ItemCategory


class Item(SQLModel, table=True):
    __tablename__ = "items"  # pyright: ignore[reportAssignmentType]
    __table_args__ = (
        # ge=0 below only checks in Python; this makes MySQL reject negative stock too.
        CheckConstraint("quantity >= 0", name="ck_items_quantity_non_negative"),
    )

    id: int | None = Field(default=None, primary_key=True)
    shop_id: int = Field(foreign_key="shops.id", index=True, ondelete="CASCADE")
    # None when the item has no category (or its category was deleted: ON DELETE SET NULL).
    category_id: int | None = Field(
        default=None, foreign_key="item_categories.id", index=True, ondelete="SET NULL"
    )
    name: str = Field(index=True, max_length=100)
    description: str | None = Field(default=None)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    # 3 decimal places so stock can be sold by weight or volume (e.g. 0.250 kg).
    quantity: Decimal = Field(ge=0, max_digits=10, decimal_places=3)
    low_stock_threshold: int = Field(ge=0, default=5)
    is_active: bool = Field(default=True)
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=DATETIME(fsp=6)
    )
    # Optional["..."] rather than "ItemCategory | None": SQLAlchemy reads a quoted
    # annotation as a single class name, so only the class name may be in quotes.
    category: Optional["ItemCategory"] = Relationship(back_populates="items")