"""All database models.

Importing this package registers every table on SQLModel.metadata,
which is what Alembic reads to autogenerate migrations.
Add each new model here.
"""

from app.models.email_verification import EmailVerification
from app.models.item import Item
from app.models.item_category import ItemCategory
from app.models.shop import Shop
from app.models.shop_category import ShopCategory
from app.models.stock_log import Stocklog, StockReasonState
from app.models.users import User

__all__ = [
    "EmailVerification",
    "Item",
    "ItemCategory",
    "Shop",
    "ShopCategory",
    "StockReasonState",
    "Stocklog",
    "User",
]
