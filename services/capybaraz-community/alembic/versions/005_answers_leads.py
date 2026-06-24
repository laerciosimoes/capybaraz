"""answers and leads tables

Revision ID: 005
Revises: 004
Create Date: 2026-06-01
"""

from alembic import op

revision = "005"
down_revision = "004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE IF NOT EXISTS answers (
            id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            post_id             UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
            professional_id     UUID NOT NULL,
            user_id             UUID NOT NULL,
            content             TEXT NOT NULL,
            created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS idx_answers_post_id ON answers(post_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_answers_professional_id ON answers(professional_id)")

    op.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            professional_id UUID NOT NULL,
            user_id         UUID,
            post_id         UUID REFERENCES posts(id) ON DELETE SET NULL,
            announcement_id UUID,
            source          VARCHAR(25) NOT NULL CHECK (source IN ('ANSWER', 'ANNOUNCEMENT_CLICK')),
            status          VARCHAR(15) NOT NULL DEFAULT 'NEW'
                CHECK (status IN ('NEW', 'VIEWED', 'CONTACTED', 'ANONYMOUS')),
            cycle_start     DATE NOT NULL DEFAULT CURRENT_DATE,
            created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS idx_leads_professional_id ON leads(professional_id, status)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_leads_cycle ON leads(professional_id, cycle_start)")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS leads")
    op.execute("DROP TABLE IF EXISTS answers")
