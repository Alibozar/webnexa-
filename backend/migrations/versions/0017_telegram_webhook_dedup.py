"""Persist Telegram webhook update IDs to prevent replay processing."""
from alembic import op
import sqlalchemy as sa

revision = "0017_telegram_webhook_dedup"
down_revision = "0016_login_attempt_throttling"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "telegram_webhook_updates",
        sa.Column("update_id", sa.BigInteger(), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("update_id"),
    )


def downgrade() -> None:
    op.drop_table("telegram_webhook_updates")
