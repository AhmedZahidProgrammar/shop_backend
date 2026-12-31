from typing import Optional

from app.models.shop import Shop
from sqlmodel import Field, SQLModel, Relationship


class ShopCategory(SQLModel, table=True):
    __tablename__ = "shop_categories"  # pyright: ignore[reportAssignmentType]

    id: int = Field(primary_key=True)
    name: str = Field(index=True)
    description: str = Field(default=None, nullable=True)
    shops: list["Shop"] = Relationship(back_populates="category", sa_relationship_kwargs={"cascade": "all, delete"})