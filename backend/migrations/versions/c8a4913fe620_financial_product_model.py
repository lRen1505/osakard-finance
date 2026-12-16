"""Financial conditions, reward classification and ETL quality issues."""

import sqlalchemy as sa
from alembic import op

revision = "c8a4913fe620"
down_revision = "b9e240cde817"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "interest_rates",
        sa.Column("rate_id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("version_id", sa.BigInteger, sa.ForeignKey("card_versions.version_id"), nullable=False),
        sa.Column("source_id", sa.BigInteger, sa.ForeignKey("data_sources.source_id"), nullable=False),
        sa.Column("rate_type", sa.String(20), nullable=False),
        sa.Column("transaction_type", sa.String(50), nullable=False),
        sa.Column("currency", sa.CHAR(3), nullable=False),
        sa.Column("min_rate", sa.Numeric(9, 4), nullable=True),
        sa.Column("max_rate", sa.Numeric(9, 4), nullable=True),
        sa.Column("is_referential", sa.Boolean, nullable=False),
        sa.Column("conditions", sa.Text, nullable=True),
        sa.Column("source_locator", sa.Text, nullable=True),
        sa.CheckConstraint(
            "min_rate <= max_rate",
            name="ck_interest_rates_range",
        ),
        sa.CheckConstraint(
            "length(trim(rate_type)) > 0",
            name="ck_interest_rates_rate_type",
        ),
        sa.CheckConstraint(
            "length(trim(transaction_type)) > 0",
            name="ck_interest_rates_transaction_type",
        ),
        sa.CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_interest_rates_currency",
        ),
        sa.CheckConstraint(
            "min_rate >= 0",
            name="ck_interest_rates_min_rate",
        ),
        sa.CheckConstraint(
            "max_rate >= 0",
            name="ck_interest_rates_max_rate",
        ),
    )
    op.create_index(
        "ix_interest_rates_version_id_rate_type", "interest_rates", ["version_id", "rate_type"]
    )
    op.create_index("ix_interest_rates_source_id", "interest_rates", ["source_id"])

    op.create_table(
        "card_fees",
        sa.Column("fee_id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("version_id", sa.BigInteger, sa.ForeignKey("card_versions.version_id"), nullable=False),
        sa.Column("source_id", sa.BigInteger, sa.ForeignKey("data_sources.source_id"), nullable=False),
        sa.Column("fee_type", sa.String(50), nullable=False),
        sa.Column("amount", sa.Numeric(14, 2), nullable=True),
        sa.Column("percentage_rate", sa.Numeric(9, 4), nullable=True),
        sa.Column("currency", sa.CHAR(3), nullable=True),
        sa.Column("frequency", sa.String(30), nullable=False),
        sa.Column("charge_method", sa.String(30), nullable=False),
        sa.Column("calculation_basis", sa.Text, nullable=True),
        sa.Column("maximum_amount", sa.Numeric(14, 2), nullable=True),
        sa.Column("conditions", sa.Text, nullable=True),
        sa.Column("source_locator", sa.Text, nullable=True),
        sa.CheckConstraint(
            "fee_type IN ('annual_membership', 'insurance', 'cash_advance_fee', "
            "'foreign_transaction_fee', 'other')",
            name="ck_card_fees_type",
        ),
        sa.CheckConstraint(
            "amount >= 0",
            name="ck_card_fees_amount",
        ),
        sa.CheckConstraint(
            "percentage_rate >= 0",
            name="ck_card_fees_percentage_rate",
        ),
        sa.CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_card_fees_currency",
        ),
        sa.CheckConstraint(
            "length(trim(frequency)) > 0",
            name="ck_card_fees_frequency",
        ),
        sa.CheckConstraint(
            "length(trim(charge_method)) > 0",
            name="ck_card_fees_charge_method",
        ),
        sa.CheckConstraint(
            "maximum_amount >= 0",
            name="ck_card_fees_maximum_amount",
        ),
    )
    op.create_index(
        "ix_card_fees_version_id_fee_type", "card_fees", ["version_id", "fee_type"]
    )
    op.create_index("ix_card_fees_source_id", "card_fees", ["source_id"])

    op.create_table(
        "waiver_rules",
        sa.Column("waiver_id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("fee_id", sa.BigInteger, sa.ForeignKey("card_fees.fee_id"), nullable=False),
        sa.Column("source_id", sa.BigInteger, sa.ForeignKey("data_sources.source_id"), nullable=False),
        sa.Column("rule_type", sa.String(50), nullable=False),
        sa.Column("minimum_amount", sa.Numeric(14, 2), nullable=True),
        sa.Column("minimum_transactions", sa.Integer, nullable=True),
        sa.Column("evaluation_period", sa.String(30), nullable=True),
        sa.Column("currency", sa.CHAR(3), nullable=True),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("is_machine_evaluable", sa.Boolean, nullable=False),
        sa.CheckConstraint(
            "rule_type IN ('minimum_monthly_spend', 'minimum_annual_spend', "
            "'minimum_transactions', 'recurring_monthly_purchase', 'other')",
            name="ck_waiver_rules_type",
        ),
        sa.CheckConstraint(
            "NOT is_machine_evaluable OR (rule_type IN ('minimum_monthly_spend', "
            "'minimum_annual_spend') AND minimum_amount IS NOT NULL AND currency IS "
            "NOT NULL) OR (rule_type IN ('minimum_transactions', "
            "'recurring_monthly_purchase') AND minimum_transactions IS NOT NULL AND "
            "length(trim(coalesce(evaluation_period, ''))) > 0)",
            name="ck_waiver_rules_evaluable",
        ),
        sa.CheckConstraint(
            "minimum_amount >= 0",
            name="ck_waiver_rules_minimum_amount",
        ),
        sa.CheckConstraint(
            "minimum_transactions >= 0",
            name="ck_waiver_rules_minimum_transactions",
        ),
        sa.CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_waiver_rules_currency",
        ),
        sa.CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_waiver_rules_description",
        ),
    )
    op.create_index("ix_waiver_rules_fee_id", "waiver_rules", ["fee_id"])
    op.create_index("ix_waiver_rules_source_id", "waiver_rules", ["source_id"])

    op.create_table(
        "card_rewards",
        sa.Column("reward_id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("version_id", sa.BigInteger, sa.ForeignKey("card_versions.version_id"), nullable=False),
        sa.Column("source_id", sa.BigInteger, sa.ForeignKey("data_sources.source_id"), nullable=False),
        sa.Column("reward_type", sa.String(30), nullable=False),
        sa.Column("reward_rate", sa.Numeric(12, 6), nullable=True),
        sa.Column("reward_unit", sa.String(30), nullable=True),
        sa.Column("maximum_reward", sa.Numeric(14, 2), nullable=True),
        sa.Column("cap_period", sa.String(30), nullable=True),
        sa.Column("category_scope", sa.String(30), nullable=False),
        sa.Column("conditions", sa.Text, nullable=True),
        sa.Column("exclusions", sa.Text, nullable=True),
        sa.Column("is_machine_evaluable", sa.Boolean, nullable=False),
        sa.Column("source_locator", sa.Text, nullable=True),
        sa.CheckConstraint(
            "reward_type IN ('cashback', 'points', 'miles', 'discount', 'other')",
            name="ck_card_rewards_type",
        ),
        sa.CheckConstraint(
            "NOT is_machine_evaluable OR (reward_rate IS NOT NULL AND "
            "length(trim(coalesce(reward_unit, ''))) > 0 AND (maximum_reward IS NULL "
            "OR length(trim(coalesce(cap_period, ''))) > 0))",
            name="ck_card_rewards_evaluable",
        ),
        sa.CheckConstraint(
            "reward_rate >= 0",
            name="ck_card_rewards_reward_rate",
        ),
        sa.CheckConstraint(
            "maximum_reward >= 0",
            name="ck_card_rewards_maximum_reward",
        ),
        sa.CheckConstraint(
            "length(trim(category_scope)) > 0",
            name="ck_card_rewards_category_scope",
        ),
    )
    op.create_index(
        "ix_card_rewards_version_id_reward_type", "card_rewards", ["version_id", "reward_type"]
    )
    op.create_index("ix_card_rewards_source_id", "card_rewards", ["source_id"])

    op.create_table(
        "spending_categories",
        sa.Column("category_id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("name", sa.String(80), nullable=False, unique=True),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False),
        sa.CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_spending_categories_name",
        ),
    )

    op.create_table(
        "reward_categories",
        sa.Column("reward_id", sa.BigInteger, sa.ForeignKey("card_rewards.reward_id"), primary_key=True),
        sa.Column("category_id", sa.BigInteger, sa.ForeignKey("spending_categories.category_id"), primary_key=True),
    )
    op.create_index("ix_reward_categories_category_id", "reward_categories", ["category_id"])

    op.create_table(
        "card_requirements",
        sa.Column("requirement_id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("version_id", sa.BigInteger, sa.ForeignKey("card_versions.version_id"), nullable=False),
        sa.Column("source_id", sa.BigInteger, sa.ForeignKey("data_sources.source_id"), nullable=False),
        sa.Column("requirement_type", sa.String(50), nullable=False),
        sa.Column("minimum_income", sa.Numeric(14, 2), nullable=True),
        sa.Column("currency", sa.CHAR(3), nullable=True),
        sa.Column("minimum_age", sa.SmallInteger, nullable=True),
        sa.Column("description", sa.Text, nullable=False),
        sa.CheckConstraint(
            "requirement_type IN ('minimum_income', 'minimum_age', 'employment', "
            "'credit_evaluation', 'documentation', 'other')",
            name="ck_card_requirements_type",
        ),
        sa.CheckConstraint(
            "minimum_income >= 0",
            name="ck_card_requirements_minimum_income",
        ),
        sa.CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_card_requirements_currency",
        ),
        sa.CheckConstraint(
            "minimum_age >= 0",
            name="ck_card_requirements_minimum_age",
        ),
        sa.CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_card_requirements_description",
        ),
    )
    op.create_index("ix_card_requirements_version_id", "card_requirements", ["version_id"])
    op.create_index("ix_card_requirements_source_id", "card_requirements", ["source_id"])

    op.create_table(
        "data_quality_issues",
        sa.Column("issue_id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("run_id", sa.BigInteger, sa.ForeignKey("etl_runs.run_id"), nullable=False),
        sa.Column("entity_name", sa.String(100), nullable=False),
        sa.Column("record_reference", sa.Text, nullable=True),
        sa.Column("issue_type", sa.String(50), nullable=False),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("detected_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "issue_type IN ('missing_value', 'duplicate_record', 'invalid_format', "
            "'inconsistent_rate', 'outdated_information', 'missing_source', "
            "'unsupported_condition')",
            name="ck_data_quality_issues_type",
        ),
        sa.CheckConstraint(
            "resolved_at >= detected_at",
            name="ck_data_quality_issues_resolution",
        ),
        sa.CheckConstraint(
            "length(trim(entity_name)) > 0",
            name="ck_data_quality_issues_entity_name",
        ),
        sa.CheckConstraint(
            "length(trim(severity)) > 0",
            name="ck_data_quality_issues_severity",
        ),
        sa.CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_data_quality_issues_description",
        ),
        sa.CheckConstraint(
            "length(trim(status)) > 0",
            name="ck_data_quality_issues_status",
        ),
    )
    op.create_index(
        "ix_data_quality_issues_run_id_status", "data_quality_issues", ["run_id", "status"]
    )

    for table in (
        "interest_rates",
        "card_fees",
        "waiver_rules",
        "card_rewards",
        "spending_categories",
        "reward_categories",
        "card_requirements",
        "data_quality_issues",
    ):
        op.execute(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"REVOKE ALL PRIVILEGES ON TABLE public.{table} "
            "FROM PUBLIC, anon, authenticated"
        )
    for sequence in (
        "interest_rates_rate_id_seq",
        "card_fees_fee_id_seq",
        "waiver_rules_waiver_id_seq",
        "card_rewards_reward_id_seq",
        "spending_categories_category_id_seq",
        "card_requirements_requirement_id_seq",
        "data_quality_issues_issue_id_seq",
    ):
        op.execute(
            f"REVOKE ALL PRIVILEGES ON SEQUENCE public.{sequence} "
            "FROM PUBLIC, anon, authenticated"
        )


def downgrade() -> None:
    op.drop_table("data_quality_issues")
    op.drop_table("card_requirements")
    op.drop_table("reward_categories")
    op.drop_table("spending_categories")
    op.drop_table("card_rewards")
    op.drop_table("waiver_rules")
    op.drop_table("card_fees")
    op.drop_table("interest_rates")
