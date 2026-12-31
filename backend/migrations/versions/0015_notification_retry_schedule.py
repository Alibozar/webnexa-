"""Add retry scheduling metadata to notifications."""
from alembic import op
import sqlalchemy as sa
revision = "0015_notification_retry_schedule"
down_revision = "0014_notification_verification_challenges"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("notifications", sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_notifications_delivery_due", "notifications", ["channel", "status", "next_attempt_at"])

def downgrade() -> None:
    op.drop_index("ix_notifications_delivery_due", table_name="notifications")
    op.drop_column("notifications", "next_attempt_at")
