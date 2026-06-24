"""announcements table

Revision ID: 006
Revises: 005
Create Date: 2026-06-01
"""

from alembic import op

revision = "006"
down_revision = "005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            professional_id UUID NOT NULL,
            type            VARCHAR(20) NOT NULL CHECK (type IN ('SERVICE', 'PRODUCT', 'TELEMEDICINE')),
            title           VARCHAR(120) NOT NULL,
            content         TEXT NOT NULL,
            external_url    TEXT,
            status          VARCHAR(10) NOT NULL DEFAULT 'ACTIVE'
                CHECK (status IN ('ACTIVE', 'PAUSED', 'EXPIRED')),
            cycle_start     DATE NOT NULL DEFAULT DATE_TRUNC('month', CURRENT_DATE),
            click_count     INT NOT NULL DEFAULT 0,
            expires_at      TIMESTAMPTZ,
            created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS idx_announcements_professional ON announcements(professional_id, status)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_announcements_active ON announcements(status, expires_at)")

    # FK from leads to announcements (was deferred until this table exists)
    op.execute("""
        ALTER TABLE leads
            ADD CONSTRAINT fk_leads_announcement
            FOREIGN KEY (announcement_id) REFERENCES announcements(id) ON DELETE SET NULL
    """)


def downgrade() -> None:
    op.execute("ALTER TABLE leads DROP CONSTRAINT IF EXISTS fk_leads_announcement")
    op.execute("DROP TABLE IF EXISTS announcements")
