"""Preserve explicit evidence of non-waivable fees."""

from alembic import op
import sqlalchemy as sa

revision = "78a24bc35ef1"
down_revision = "f832ad1c2470"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("card_fees", sa.Column("no_waiver_verified", sa.Boolean(),
                                        nullable=False, server_default=sa.false()))
    op.create_check_constraint("ck_fee_no_waiver_locator", "card_fees",
                               "NOT no_waiver_verified OR length(trim(coalesce(source_locator, ''))) > 0")
    op.create_unique_constraint("uq_fee_waiver_evidence", "card_fees", ["fee_id", "no_waiver_verified"])
    # A constant false discriminator makes the FK enforce the invariant in both
    # directions, including concurrent rule inserts and evidence edits.
    op.add_column("waiver_rules", sa.Column("fee_no_waiver_verified", sa.Boolean(),
                                           nullable=False, server_default=sa.false()))
    op.create_check_constraint("ck_rule_allows_waivers", "waiver_rules", "NOT fee_no_waiver_verified")
    op.create_foreign_key("fk_rule_fee_allows_waivers", "waiver_rules", "card_fees",
                          ["fee_id", "fee_no_waiver_verified"], ["fee_id", "no_waiver_verified"])


def downgrade():
    op.drop_constraint("fk_rule_fee_allows_waivers", "waiver_rules", type_="foreignkey")
    op.drop_constraint("ck_rule_allows_waivers", "waiver_rules", type_="check")
    op.drop_column("waiver_rules", "fee_no_waiver_verified")
    op.drop_constraint("uq_fee_waiver_evidence", "card_fees", type_="unique")
    op.drop_constraint("ck_fee_no_waiver_locator", "card_fees", type_="check")
    op.drop_column("card_fees", "no_waiver_verified")
