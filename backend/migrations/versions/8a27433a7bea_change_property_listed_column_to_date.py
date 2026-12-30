
"""change property listed column to date

Revision ID: 8a27433a7bea
Revises: 757e896ba7b3
Create Date: 2026-12-30 17:28:57.840446

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "8a27433a7bea"
down_revision: Union[str, Sequence[str], None] = "757e896ba7b3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Convert property listing dates from VARCHAR to DATE."""

    op.alter_column(
        "properties",
        "listed",
        existing_type=sa.VARCHAR(length=100),
        type_=sa.Date(),
        existing_nullable=True,
        postgresql_using="listed::date",
    )


def downgrade() -> None:
    """Convert property listing dates back from DATE to VARCHAR."""

    op.alter_column(
        "properties",
        "listed",
        existing_type=sa.Date(),
        type_=sa.VARCHAR(length=100),
        existing_nullable=True,
        postgresql_using="listed::varchar",
    )
