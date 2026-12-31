"""Add leases and durable dead-letter state to customer ledger outbox."""
from alembic import op
import sqlalchemy as sa

revision = "0013_customer_outbox_leases"
down_revision = "0012_customer_ledger_outbox"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("customer_ledger_outbox", sa.Column("lease_until", sa.DateTime(timezone=True), nullable=True))
    op.drop_constraint("ck_customer_ledger_outbox_status", "customer_ledger_outbox", type_="check")
    op.create_check_constraint("ck_customer_ledger_outbox_status", "customer_ledger_outbox",
        "status IN ('pending','processing','delivered','failed','dead_letter')")
    op.create_index("ix_customer_ledger_outbox_lease", "customer_ledger_outbox", ["lease_until"],
        postgresql_where=sa.text("status = 'processing'"))

def downgrade() -> None:
    op.drop_index("ix_customer_ledger_outbox_lease", table_name="customer_ledger_outbox")
    op.execute("UPDATE customer_ledger_outbox SET status='failed' WHERE status='dead_letter'")
    op.drop_constraint("ck_customer_ledger_outbox_status", "customer_ledger_outbox", type_="check")
    op.create_check_constraint("ck_customer_ledger_outbox_status", "customer_ledger_outbox",
        "status IN ('pending','processing','delivered','failed')")
    op.drop_column("customer_ledger_outbox", "lease_until")
