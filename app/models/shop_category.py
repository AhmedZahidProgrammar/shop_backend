from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

# Imported for type hints only: a runtime import would be circular,
# because shop.py imports ShopCategory.
if TYPE_CHECKING:
    from app.models.shop import Shop


class ShopCategory(SQLModel, table=True):
    __tablename__ = "shop_categories"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    # unique=True: no two categories may share a name (enforced by MySQL).
    name: str = Field(index=True, unique=True, max_length=100)
    description: str | None = None
    shops: list["Shop"] = Relationship(
        back_populates="category",
    )
