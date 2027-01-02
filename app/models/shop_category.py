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
    # Shown on the category chips in the app, so new categories need no app update.
    # Hex colour such as "#2E7D32"; the app makes the light chip background from it.
    color: str | None = Field(default=None, max_length=7, pattern=r"^#[0-9A-Fa-f]{6}$")
    # A Material icon name such as "local_pharmacy". The app maps known names to
    # its Icons and shows a default icon for NULL or unknown names.
    icon: str | None = Field(default=None, max_length=50)
    # Order of the chips in the app, lowest first.
    # server_default: MySQL fills these in for rows that already exist.
    sort_order: int = Field(default=0, sa_column_kwargs={"server_default": "0"})
    # False hides the category from the app without deleting it.
    is_active: bool = Field(default=True, sa_column_kwargs={"server_default": "1"})
    shops: list["Shop"] = Relationship(
        back_populates="category",
    )
