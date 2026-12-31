"""Create project notification event outbox."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0021_project_event_outbox"
down_revision = "0020_notification_leases"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "project_event_outbox",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("aggregate_type", sa.String(length=40), nullable=False),
        sa.Column("aggregate_id", sa.Uuid(), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="pending", nullable=False),
        sa.Column("attempts", sa.Integer(), server_default="0", nullable=False),
        sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("claim_token", sa.Uuid(), nullable=True),
        sa.Column("claimed_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_project_event_outbox_dispatch",
        "project_event_outbox",
        ["status", "next_attempt_at", "created_at"],
    )
    op.create_index(
        "ix_project_event_outbox_claimed_until",
        "project_event_outbox",
        ["claimed_until"],
    )


def downgrade() -> None:
    op.drop_index("ix_project_event_outbox_claimed_until", table_name="project_event_outbox")
    op.drop_index("ix_project_event_outbox_dispatch", table_name="project_event_outbox")
    op.drop_table("project_event_outbox")
