"""create lgpd_consents and lgpd_requests tables

Revision ID: 002
Revises: 001
Create Date: 2026-06-01
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, INET

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "lgpd_consents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID(as_uuid=True), nullable=False),
        sa.Column("purpose", sa.String(30), nullable=False),
        sa.Column("granted", sa.Boolean, nullable=False),
        sa.Column("ip_address", INET, nullable=False),
        sa.Column("user_agent", sa.Text, nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_lgpd_consents_user_purpose", "lgpd_consents", ["user_id", "purpose"])

    op.create_table(
        "lgpd_requests",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID(as_uuid=True), nullable=False),
        sa.Column("type", sa.String(10), nullable=False),
        sa.Column("status", sa.String(15), nullable=False, server_default="PENDING"),
        sa.Column("requested_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("deadline_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("completed_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("export_url", sa.String(512), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
    )
    op.create_index("ix_lgpd_requests_user_id", "lgpd_requests", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_lgpd_requests_user_id", table_name="lgpd_requests")
    op.drop_table("lgpd_requests")
    op.drop_index("ix_lgpd_consents_user_purpose", table_name="lgpd_consents")
    op.drop_table("lgpd_consents")
