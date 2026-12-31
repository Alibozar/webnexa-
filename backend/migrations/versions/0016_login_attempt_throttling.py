"""Add persistent login attempt throttling."""
from alembic import op
import sqlalchemy as sa

revision = "0016_login_attempt_throttling"
down_revision = "0015_notification_retry_schedule"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "login_attempts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("key_hash", sa.String(length=64), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("window_started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("blocked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("key_hash"),
    )
    op.create_index("ix_login_attempts_blocked_until", "login_attempts", ["blocked_until"])

def downgrade() -> None:
    op.drop_index("ix_login_attempts_blocked_until", table_name="login_attempts")
    op.drop_table("login_attempts")
