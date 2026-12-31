"""Create customer ledger transactional outbox."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0012_customer_ledger_outbox"
down_revision = "0011_operational_posting"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("customer_ledger_outbox",
        sa.Column("event_id", sa.String(64), primary_key=True),
        sa.Column("idempotency_key", sa.String(200), nullable=False),
        sa.Column("event_type", sa.String(80), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("status", sa.String(16), server_default="pending", nullable=False),
        sa.Column("attempts", sa.Integer(), server_default="0", nullable=False),
        sa.Column("last_error", sa.String(500)),
        sa.Column("retry_after", sa.DateTime(timezone=True)),
        sa.Column("response", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("delivered_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("idempotency_key", name="uq_customer_ledger_outbox_idempotency_key"),
        sa.CheckConstraint("status IN ('pending','processing','delivered','failed')", name="ck_customer_ledger_outbox_status"),
        sa.CheckConstraint("attempts >= 0", name="ck_customer_ledger_outbox_attempts"))
    op.create_index("ix_customer_ledger_outbox_pending", "customer_ledger_outbox",
        ["retry_after", "created_at"], postgresql_where=sa.text("status IN ('pending','failed')"))

def downgrade() -> None:
    op.drop_index("ix_customer_ledger_outbox_pending", table_name="customer_ledger_outbox")
    op.drop_table("customer_ledger_outbox")
