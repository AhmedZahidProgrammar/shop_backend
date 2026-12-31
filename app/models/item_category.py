from sqlmodel import Relationship, SQLModel, Field
from models.item import Item

class ItemCategory(SQLModel):
    __tablename__ = "item_categories"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, max_length=100)
    shop_id: int = Field(foreign_key="shops.id", index=True)
    items: list["Item"] = Relationship(back_populates="category", sa_relationship_kwargs={"cascade": "all, delete"})

    