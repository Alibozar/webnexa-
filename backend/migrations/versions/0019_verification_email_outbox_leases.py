"""Add expiring worker leases to verification email outbox."""
from alembic import op
import sqlalchemy as sa

revision = "0019_verification_email_outbox_leases"
down_revision = "0018_verification_email_outbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "verification_email_outbox",
        sa.Column("claim_token", sa.Uuid(), nullable=True),
    )
    op.add_column(
        "verification_email_outbox",
        sa.Column("claimed_until", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_verification_email_outbox_claim_token",
        "verification_email_outbox",
        ["claim_token"],
    )
    op.create_index(
        "ix_verification_email_outbox_claimed_until",
        "verification_email_outbox",
        ["claimed_until"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_verification_email_outbox_claimed_until",
        table_name="verification_email_outbox",
    )
    op.drop_index(
        "ix_verification_email_outbox_claim_token",
        table_name="verification_email_outbox",
    )
    op.drop_column("verification_email_outbox", "claimed_until")
    op.drop_column("verification_email_outbox", "claim_token")
