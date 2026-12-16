"""Track source observations, ETL runs and financial versions."""

import sqlalchemy as sa
from alembic import op

revision = "b9e240cde817"
down_revision = "4cc94c6387c0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "data_sources",
        sa.Column("source_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("source_type", sa.String(50), nullable=False),
        sa.Column("publisher", sa.String(150), nullable=False),
        sa.Column("title", sa.Text, nullable=True),
        sa.Column("source_url", sa.Text, nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_date", sa.Date, nullable=True),
        sa.Column("content_hash", sa.String(64), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.CheckConstraint(
            "source_type IN ('official_website', 'bank_tariff', 'product_document', "
            "'sbs', 'other_official_source')",
            name="ck_data_sources_type",
        ),
        sa.CheckConstraint(
            "length(trim(publisher)) > 0",
            name="ck_data_sources_publisher",
        ),
        sa.CheckConstraint(
            "length(trim(source_url)) > 0",
            name="ck_data_sources_url",
        ),
        sa.CheckConstraint(
            "content_hash ~ '^[0-9a-fA-F]{64}$'", name="ck_data_sources_hash"
        ),
    )
    op.create_index("ix_data_sources_retrieved_at", "data_sources", ["retrieved_at"])
    op.create_table(
        "etl_runs",
        sa.Column("run_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("pipeline_name", sa.String(100), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("records_processed", sa.Integer, nullable=False),
        sa.Column("records_inserted", sa.Integer, nullable=False),
        sa.Column("records_updated", sa.Integer, nullable=False),
        sa.Column("records_rejected", sa.Integer, nullable=False),
        sa.Column("execution_notes", sa.Text, nullable=True),
        sa.CheckConstraint(
            "length(trim(pipeline_name)) > 0",
            name="ck_etl_runs_name",
        ),
        sa.CheckConstraint(
            "status IN ('running', 'success', 'partial_success', 'failed')",
            name="ck_etl_runs_status",
        ),
        sa.CheckConstraint(
            "finished_at IS NULL OR finished_at >= started_at",
            name="ck_etl_runs_duration",
        ),
        sa.CheckConstraint(
            "records_processed >= 0 AND records_inserted >= 0 AND records_updated >= 0 "
            "AND records_rejected >= 0",
            name="ck_etl_runs_counts",
        ),
    )
    op.create_index("ix_etl_runs_started_at_status", "etl_runs", ["started_at", "status"])
    op.create_table(
        "card_versions",
        sa.Column("version_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("card_id", sa.BigInteger, sa.ForeignKey("credit_cards.card_id"), nullable=False),
        sa.Column("source_id", sa.BigInteger, sa.ForeignKey("data_sources.source_id"), nullable=False),
        sa.Column("etl_run_id", sa.BigInteger, sa.ForeignKey("etl_runs.run_id"), nullable=True),
        sa.Column("version_number", sa.Integer, nullable=False),
        sa.Column("effective_from", sa.Date, nullable=True),
        sa.Column("effective_to", sa.Date, nullable=True),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("superseded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("validation_status", sa.String(30), nullable=False),
        sa.CheckConstraint(
            "version_number > 0",
            name="ck_card_versions_number",
        ),
        sa.CheckConstraint(
            "effective_to IS NULL OR effective_from IS NULL OR effective_to >= "
            "effective_from",
            name="ck_card_versions_dates",
        ),
        sa.CheckConstraint(
            "validation_status IN ('pending', 'validated', 'rejected', 'published', "
            "'superseded')",
            name="ck_card_versions_status",
        ),
        sa.CheckConstraint(
            "(validation_status = 'published' AND published_at IS NOT NULL AND "
            "superseded_at IS NULL) OR (validation_status = 'superseded' AND published_at "
            "IS NOT NULL AND superseded_at IS NOT NULL AND superseded_at >= published_at) "
            "OR (validation_status IN ('pending', 'validated', 'rejected') AND "
            "published_at IS NULL AND superseded_at IS NULL)",
            name="ck_card_versions_publication",
        ),
        sa.UniqueConstraint("card_id", "version_number", name="uq_card_versions_number"),
    )
    op.create_index("ix_card_versions_card_id_validation_status", "card_versions", ["card_id", "validation_status"])
    op.create_index(
        "uq_card_versions_published",
        "card_versions",
        ["card_id"],
        unique=True,
        postgresql_where=sa.text(
            "validation_status = 'published' AND superseded_at IS NULL"
        ),
    )
    op.create_index("ix_card_versions_source_id", "card_versions", ["source_id"])
    op.create_index("ix_card_versions_etl_run_id", "card_versions", ["etl_run_id"])

    for table in ("data_sources", "etl_runs", "card_versions"):
        op.execute(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"REVOKE ALL PRIVILEGES ON TABLE public.{table} "
            "FROM PUBLIC, anon, authenticated"
        )
    op.execute(
        "REVOKE ALL PRIVILEGES ON SEQUENCE public.data_sources_source_id_seq, "
        "public.etl_runs_run_id_seq, public.card_versions_version_id_seq "
        "FROM PUBLIC, anon, authenticated"
    )


def downgrade() -> None:
    op.drop_table("card_versions")
    op.drop_table("etl_runs")
    op.drop_table("data_sources")
