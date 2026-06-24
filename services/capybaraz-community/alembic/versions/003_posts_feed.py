"""posts feed tables

Revision ID: 003
Revises: 002
Create Date: 2026-06-01
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id     UUID NOT NULL,
            type        VARCHAR(10) NOT NULL CHECK (type IN ('QUESTION', 'TIP')),
            title       TEXT,
            content     TEXT NOT NULL,
            status      VARCHAR(10) NOT NULL DEFAULT 'PUBLISHED' CHECK (status IN ('PUBLISHED', 'HIDDEN', 'DELETED')),
            likes_count INTEGER NOT NULL DEFAULT 0,
            comments_count INTEGER NOT NULL DEFAULT 0,
            answers_count INTEGER NOT NULL DEFAULT 0,
            has_professional_answer BOOLEAN NOT NULL DEFAULT FALSE,
            feed_score  FLOAT NOT NULL DEFAULT 0,
            created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS idx_posts_user_id ON posts(user_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_posts_feed_score ON posts(feed_score DESC, created_at DESC)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_posts_created_at ON posts(created_at DESC)")

    op.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            post_id    UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
            user_id    UUID NOT NULL,
            content    TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS idx_comments_post_id ON comments(post_id)")

    op.execute("""
        CREATE TABLE IF NOT EXISTS likes (
            user_id    UUID NOT NULL,
            post_id    UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            PRIMARY KEY (user_id, post_id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS content_reports (
            id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            reporter_id UUID NOT NULL,
            post_id    UUID REFERENCES posts(id) ON DELETE CASCADE,
            reason     VARCHAR(30) NOT NULL CHECK (reason IN ('SPAM', 'MISINFORMATION', 'HARASSMENT', 'INAPPROPRIATE')),
            notes      TEXT,
            status     VARCHAR(10) NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'REVIEWED', 'DISMISSED')),
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS idx_reports_post_id ON content_reports(post_id)")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS content_reports")
    op.execute("DROP TABLE IF EXISTS likes")
    op.execute("DROP TABLE IF EXISTS comments")
    op.execute("DROP TABLE IF EXISTS posts")
