"""Add QA/QC dashboard data and notifications.

Revision ID: 38c2d1497a6e
Revises: 02210b8939bd
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "38c2d1497a6e"
down_revision: Union[str, Sequence[str], None] = "02210b8939bd"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "audits",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("status", sa.Enum("completed", "in_progress", "overdue", "on_track", name="auditstatus"), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("completed_date", sa.Date(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_audits_status", "audits", ["status"])
    op.create_index("ix_audits_due_date", "audits", ["due_date"])
    op.create_index("ix_audits_status_due_date", "audits", ["status", "due_date"])
    op.create_table(
        "findings",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("source", sa.Enum("internal", "external", name="findingsource"), nullable=False),
        sa.Column("status", sa.Enum("open", "closed", name="findingstatus"), nullable=False),
        sa.Column("created_date", sa.Date(), nullable=False),
        sa.Column("closed_date", sa.Date(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_findings_source", "findings", ["source"])
    op.create_index("ix_findings_status", "findings", ["status"])
    op.create_index("ix_findings_created_date", "findings", ["created_date"])
    op.create_index("ix_findings_created_status", "findings", ["created_date", "status"])
    op.create_table(
        "controlled_documents",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("compliant", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_controlled_documents_due_date", "controlled_documents", ["due_date"])
    op.create_table(
        "customer_surveys",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("survey_date", sa.Date(), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_customer_surveys_survey_date", "customer_surveys", ["survey_date"])
    op.create_table(
        "weld_repairs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("repair_date", sa.Date(), nullable=False),
        sa.Column("inspected_welds", sa.Integer(), nullable=False),
        sa.Column("repaired_welds", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_weld_repairs_repair_date", "weld_repairs", ["repair_date"])
    op.create_table(
        "notifications",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_notifications_user_id", "notifications", ["user_id"])
    op.create_index("ix_notifications_is_read", "notifications", ["is_read"])


def downgrade() -> None:
    op.drop_table("notifications")
    op.drop_index("ix_weld_repairs_repair_date", table_name="weld_repairs")
    op.drop_table("weld_repairs")
    op.drop_index("ix_customer_surveys_survey_date", table_name="customer_surveys")
    op.drop_table("customer_surveys")
    op.drop_index("ix_controlled_documents_due_date", table_name="controlled_documents")
    op.drop_table("controlled_documents")
    op.drop_index("ix_findings_created_status", table_name="findings")
    op.drop_index("ix_findings_created_date", table_name="findings")
    op.drop_index("ix_findings_status", table_name="findings")
    op.drop_index("ix_findings_source", table_name="findings")
    op.drop_table("findings")
    op.drop_index("ix_audits_status_due_date", table_name="audits")
    op.drop_index("ix_audits_due_date", table_name="audits")
    op.drop_index("ix_audits_status", table_name="audits")
    op.drop_table("audits")
    op.execute("DROP TYPE auditstatus")
    op.execute("DROP TYPE findingsource")
    op.execute("DROP TYPE findingstatus")
