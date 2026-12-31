"""Add durable external notification delivery attempt records."""
from alembic import op
import sqlalchemy as sa

revision = "0022_delivery_attempts"
down_revision = "0021_project_event_outbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "notification_delivery_attempts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("notification_id", sa.Uuid(), nullable=False),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column("channel", sa.String(length=20), nullable=False),
        sa.Column("provider", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="started"),
        sa.Column("correlation_id", sa.String(length=120), nullable=True),
        sa.Column("provider_message_id", sa.String(length=180), nullable=True),
        sa.Column("sanitized_error_code", sa.String(length=80), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("provider_accepted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["notification_id"], ["notifications.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "notification_id", "attempt_number",
            name="uq_notification_delivery_attempt_number",
        ),
    )
    op.create_index(
        "ix_notification_delivery_attempts_notification_id",
        "notification_delivery_attempts", ["notification_id"],
    )
    op.create_index(
        "ix_notification_delivery_attempts_status",
        "notification_delivery_attempts", ["status"],
    )
    op.create_index(
        "ix_notification_delivery_attempts_correlation_id",
        "notification_delivery_attempts", ["correlation_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_notification_delivery_attempts_correlation_id", table_name="notification_delivery_attempts")
    op.drop_index("ix_notification_delivery_attempts_status", table_name="notification_delivery_attempts")
    op.drop_index("ix_notification_delivery_attempts_notification_id", table_name="notification_delivery_attempts")
    op.drop_table("notification_delivery_attempts")
