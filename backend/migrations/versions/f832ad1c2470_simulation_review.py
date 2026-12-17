"""Require independent confirmation of cost and cashback coverage."""

import sqlalchemy as sa
from alembic import op

revision = "f832ad1c2470"
down_revision = "c8a4913fe620"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for name in ("fees_verified", "cashback_verified"):
        op.add_column("card_versions", sa.Column(name, sa.Boolean(), nullable=False,
                                                 server_default=sa.false()))


def downgrade() -> None:
    op.drop_column("card_versions", "cashback_verified")
    op.drop_column("card_versions", "fees_verified")
