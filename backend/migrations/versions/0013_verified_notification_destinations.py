"""Add verification state for outbound notification destinations."""
from alembic import op
import sqlalchemy as sa

revision = "0013_verified_notification_destinations"
down_revision = "0012_notification_preferences"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("users", sa.Column("email_verified_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("telegram_chat_id", sa.String(length=80), nullable=True))
    op.add_column("users", sa.Column("telegram_verified_at", sa.DateTime(timezone=True), nullable=True))

def downgrade() -> None:
    op.drop_column("users", "telegram_verified_at")
    op.drop_column("users", "telegram_chat_id")
    op.drop_column("users", "email_verified_at")
