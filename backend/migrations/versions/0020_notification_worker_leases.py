"""Add expiring leases to email and Telegram notification delivery."""
from alembic import op
import sqlalchemy as sa

revision = "0020_notification_worker_leases"
down_revision = "0019_verification_email_outbox_leases"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("notifications", sa.Column("claim_token", sa.Uuid(), nullable=True))
    op.add_column("notifications", sa.Column("claimed_until", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_notifications_claim_token", "notifications", ["claim_token"])
    op.create_index("ix_notifications_claimed_until", "notifications", ["claimed_until"])


def downgrade() -> None:
    op.drop_index("ix_notifications_claimed_until", table_name="notifications")
    op.drop_index("ix_notifications_claim_token", table_name="notifications")
    op.drop_column("notifications", "claimed_until")
    op.drop_column("notifications", "claim_token")
