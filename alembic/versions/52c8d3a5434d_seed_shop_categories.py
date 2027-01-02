"""seed shop categories

Revision ID: 52c8d3a5434d
Revises: 6f877b316850
Create Date: 2027-01-02 10:40:15.229745

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = '52c8d3a5434d'
down_revision: Union[str, Sequence[str], None] = '6f877b316850'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# A minimal description of the table, just for this migration.
# Don't import the ShopCategory model here: models change over time, but this
# migration must keep working exactly as written, even years from now.
shop_categories = sa.table(
    "shop_categories",
    sa.column("name", sa.String),
)

CATEGORIES = ["Grocery", "Pharmacy", "Bakery", "Electronics", "Clothing", "Other"]


def upgrade() -> None:
    """Insert the starting shop categories."""
    op.bulk_insert(shop_categories, [{"name": name} for name in CATEGORIES])


def downgrade() -> None:
    """Remove exactly the categories that upgrade() inserted.

    If a shop still uses one of them, MySQL refuses (ON DELETE RESTRICT on
    shops.shop_category_id), so this cannot silently delete categories in use.
    """
    op.execute(
        shop_categories.delete().where(shop_categories.c.name.in_(CATEGORIES))
    )
