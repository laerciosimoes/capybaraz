"""professional profiles table

Revision ID: 004
Revises: 003
Create Date: 2026-06-01
"""

from alembic import op

revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE IF NOT EXISTS professional_profiles (
            id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id             UUID NOT NULL UNIQUE,
            specialties         TEXT[] NOT NULL DEFAULT '{}',
            credential_number   VARCHAR(50) NOT NULL,
            credential_body     VARCHAR(20) NOT NULL,
            credential_state    VARCHAR(2) NOT NULL,
            verification_status VARCHAR(20) NOT NULL DEFAULT 'PENDING'
                CHECK (verification_status IN ('PENDING', 'VERIFIED', 'REJECTED', 'SUSPENDED')),
            subscription_tier   VARCHAR(10) NOT NULL DEFAULT 'NONE'
                CHECK (subscription_tier IN ('NONE', 'STARTER', 'PRO', 'CLINIC')),
            website             TEXT,
            linkedin            TEXT,
            rejection_reason    TEXT,
            verified_at         TIMESTAMPTZ,
            created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS idx_prof_profiles_user_id ON professional_profiles(user_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_prof_profiles_status ON professional_profiles(verification_status)")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS professional_profiles")
