"""Edit book_copy (inv.numb) table v2

Revision ID: 17f23ddd02df
Revises: bce75ec94fe7
Create Date: 2026-11-22 13:08:41.538694

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '17f23ddd02df'
down_revision: Union[str, Sequence[str], None] = 'bce75ec94fe7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "CREATE SEQUENCE IF NOT EXISTS inventory_number_seq START WITH 1 INCREMENT BY 1"
    )
    op.alter_column(
        "book_copies",
        "inventory_number",
        existing_type=sa.String(length=15),
        existing_nullable=False,
        server_default=sa.text(
            "'inv_' || LPAD(nextval('inventory_number_seq')::text, 10, '0')"
        ),
    )


def downgrade() -> None:
    op.alter_column(
        "book_copies",
        "inventory_number",
        existing_type=sa.String(length=15),
        existing_nullable=False,
        server_default=None,
    )
    op.execute("DROP SEQUENCE IF EXISTS inventory_number_seq")
