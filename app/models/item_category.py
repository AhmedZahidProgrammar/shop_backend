from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint

# Imported for type hints only: a runtime import would be circular,
# because item.py imports ItemCategory.
if TYPE_CHECKING:
    from app.models.item import Item


class ItemCategory(SQLModel, table=True):
    __tablename__ = "item_categories"  # pyright: ignore[reportAssignmentType]
    __table_args__ = (
        # A category name must be unique within one shop; two shops may both have "Fruit".
        # shop_id comes first, so this index also serves lookups and the FK on shop_id.
        UniqueConstraint("shop_id", "name", name="uq_item_categories_shop_id_name"),
    )

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    shop_id: int = Field(foreign_key="shops.id", ondelete="CASCADE")
    items: list["Item"] = Relationship(back_populates="category")

    