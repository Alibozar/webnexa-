"""Add idempotency keys for workflow notifications."""
from alembic import op
import sqlalchemy as sa

revision = "0011_notification_event_keys"
down_revision = "0010_notifications"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("notifications", sa.Column("event_key", sa.String(180), nullable=True))
    op.create_unique_constraint("uq_notifications_event_key", "notifications", ["event_key"])

def downgrade() -> None:
    op.drop_constraint("uq_notifications_event_key", "notifications", type_="unique")
    op.drop_column("notifications", "event_key")
