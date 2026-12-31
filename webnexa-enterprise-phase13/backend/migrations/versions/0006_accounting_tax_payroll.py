"""Add configurable tax rules and payroll register."""
from alembic import op
from sqlalchemy import inspect
from app.models import TaxRule, PayrollRecord

revision = "0006_accounting_tax_payroll"
down_revision = "0005_operations_automation"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    # 0001 legacy migration calls Base.metadata.create_all(), which can create
    # current metadata tables ahead of their numbered migration. Guard each table.
    for model in (TaxRule, PayrollRecord):
        if model.__tablename__ not in existing:
            model.__table__.create(bind=bind)


def downgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for name in ("payroll_records", "tax_rules"):
        if name in existing:
            op.drop_table(name)
