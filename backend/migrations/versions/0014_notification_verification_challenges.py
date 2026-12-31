"""Create expiring single-use notification verification challenges."""
from alembic import op
import sqlalchemy as sa
revision = "0014_notification_verification_challenges"
down_revision = "0013_verified_notification_destinations"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "notification_verification_challenges",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("channel", sa.String(length=16), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash", name="uq_notification_challenge_token_hash"),
    )
    op.create_index("ix_notification_verification_challenges_user_id", "notification_verification_challenges", ["user_id"])
    op.create_index("ix_notification_challenge_user_channel", "notification_verification_challenges", ["user_id", "channel"])

def downgrade() -> None:
    op.drop_index("ix_notification_challenge_user_channel", table_name="notification_verification_challenges")
    op.drop_index("ix_notification_verification_challenges_user_id", table_name="notification_verification_challenges")
    op.drop_table("notification_verification_challenges")
