"""Add encrypted email verification outbox."""
from alembic import op
import sqlalchemy as sa

revision = "0018_verification_email_outbox"
down_revision = "0017_telegram_webhook_dedup"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "verification_email_outbox",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("recipient", sa.String(length=320), nullable=False),
        sa.Column("token_ciphertext", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="queued"),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_verification_email_outbox_status", "verification_email_outbox", ["status"])


def downgrade() -> None:
    op.drop_index("ix_verification_email_outbox_status", table_name="verification_email_outbox")
    op.drop_table("verification_email_outbox")
