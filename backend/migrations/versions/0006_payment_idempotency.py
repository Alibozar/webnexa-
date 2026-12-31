"""Add payment idempotency key with unique constraint."""
from alembic import op
import sqlalchemy as sa

revision = "0006_payment_idempotency"
down_revision = "0005_billing"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("payments", sa.Column("idempotency_key", sa.String(length=128), nullable=True))
    op.create_index("ix_payments_idempotency_key", "payments", ["idempotency_key"], unique=True)

def downgrade() -> None:
    op.drop_index("ix_payments_idempotency_key", table_name="payments")
    op.drop_column("payments", "idempotency_key")
