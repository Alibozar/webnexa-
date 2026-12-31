"""Add enterprise double-entry general ledger tables."""
from alembic import op
from sqlalchemy import inspect
from app.models import LedgerAccount, JournalEntry, JournalLine

revision = "0007_double_entry_ledger"
down_revision = "0006_accounting_tax_payroll"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for model in (LedgerAccount, JournalEntry, JournalLine):
        if model.__tablename__ not in existing:
            model.__table__.create(bind=bind)


def downgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for name in ("journal_lines", "journal_entries", "ledger_accounts"):
        if name in existing:
            op.drop_table(name)
