"""performance indexes

Revision ID: 007
Revises: 006
Create Date: 2026-06-01
"""

from alembic import op

revision = "007"
down_revision = "006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Composite index for paginated authenticated feed (status filter + score-based cursor)
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_posts_feed_auth
        ON posts (status, feed_score DESC, created_at DESC)
    """)
    # Partial index for active published posts only
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_posts_published
        ON posts (feed_score DESC, created_at DESC)
        WHERE status = 'PUBLISHED'
    """)
    # Speed up lead status filtering
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_leads_status_created
        ON leads (professional_id, status, created_at DESC)
    """)
    # Speed up anonymous LGPD deletion queries
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_lgpd_requests_pending
        ON lgpd_requests (status, deadline_at)
        WHERE status = 'PENDING'
    """)


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS idx_posts_feed_auth")
    op.execute("DROP INDEX IF EXISTS idx_posts_published")
    op.execute("DROP INDEX IF EXISTS idx_leads_status_created")
    op.execute("DROP INDEX IF EXISTS idx_lgpd_requests_pending")
