from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

# Imported for type hints only: a runtime import would be circular,
# because item.py imports ItemCategory.
if TYPE_CHECKING:
    from models.item import Item


class ItemCategory(SQLModel, table=True):
    __tablename__ = "item_categories"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, max_length=100)
    shop_id: int = Field(foreign_key="shops.id", index=True, ondelete="CASCADE")
    items: list["Item"] = Relationship(back_populates="category", sa_relationship_kwargs={"cascade": "all, delete"})

    