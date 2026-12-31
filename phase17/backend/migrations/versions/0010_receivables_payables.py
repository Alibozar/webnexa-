"""Create supplier bills and payments."""
from alembic import op
from sqlalchemy import inspect
from app.models import SupplierBill, SupplierBillPayment

revision = "0010_receivables_payables"
down_revision = "0009_bank_reconciliation"
branch_labels = None
depends_on = None


def upgrade():
    existing = set(inspect(op.get_bind()).get_table_names())
    if SupplierBill.__tablename__ not in existing:
        SupplierBill.__table__.create(bind=op.get_bind())
    if SupplierBillPayment.__tablename__ not in existing:
        SupplierBillPayment.__table__.create(bind=op.get_bind())


def downgrade():
    existing = set(inspect(op.get_bind()).get_table_names())
    if SupplierBillPayment.__tablename__ in existing:
        SupplierBillPayment.__table__.drop(bind=op.get_bind())
    if SupplierBill.__tablename__ in existing:
        SupplierBill.__table__.drop(bind=op.get_bind())
