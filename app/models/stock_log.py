from datetime import UTC, datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy.dialects.mysql import DATETIME
from sqlmodel import Field, SQLModel


class StockReasonState(str, Enum):
    RESTOCK = "restock"
    SOLD = "sold"
    DAMAGED = "damaged"
    CORRECTION = "correction"

class Stocklog(SQLModel, table=True):
    __tablename__ = "stock_logs"  # pyright: ignore[reportAssignmentType]

    id: int | None = Field(default=None, primary_key=True)
    item_id: int = Field(foreign_key="items.id", index=True, ondelete="CASCADE")
    # Stock amounts use 3 decimal places, matching items.quantity.
    change: Decimal = Field(gt=0, max_digits=10, decimal_places=3)
    reason: StockReasonState = Field()
    quantity_after: Decimal = Field(ge=0, max_digits=10, decimal_places=3)
    created_by: int = Field(foreign_key="users.id", index=True, ondelete="RESTRICT")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=DATETIME(fsp=6)
    )
