"""harden database table permissions

Revision ID: 4cc94c6387c0
Revises: 54a50b01ad55
Create Date: 2026-12-11 19:51:10.779276

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '4cc94c6387c0'
down_revision: Union[str, Sequence[str], None] = '54a50b01ad55'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Harden database table permissions."""

    op.execute(
        "ALTER TABLE public.banks "
        "ENABLE ROW LEVEL SECURITY"
    )

    op.execute(
        "ALTER TABLE public.alembic_version "
        "ENABLE ROW LEVEL SECURITY"
    )

    op.execute(
        "REVOKE ALL PRIVILEGES ON TABLE "
        "public.banks, public.alembic_version "
        "FROM PUBLIC, anon, authenticated"
    )
    
    op.execute(
        "REVOKE ALL PRIVILEGES ON SEQUENCE "
        "public.banks_bank_id_seq, "
        "public.credit_cards_card_id_seq "
        "FROM PUBLIC, anon, authenticated"
    )


def downgrade() -> None:
    """Preserve security restrictions during rollback."""

    # Security restrictions are intentionally preserved.
    # Restoring previous privileges requires manual review.

    pass