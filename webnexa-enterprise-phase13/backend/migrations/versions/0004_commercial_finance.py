"""Add commercial and finance management records."""
from alembic import op
from sqlalchemy import inspect
from app.models import ServicePrice, CommercialQuote, ContractRecord, InvoiceRecord, PaymentRecord, ExpenseRecord

revision = "0004_commercial_finance"
down_revision = "0003_crm_sales_projects"
branch_labels = None
depends_on = None

MODELS = (ServicePrice, CommercialQuote, ContractRecord, InvoiceRecord, PaymentRecord, ExpenseRecord)

def upgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for model in MODELS:
        if model.__tablename__ not in existing:
            model.__table__.create(bind=bind)

def downgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for model in reversed(MODELS):
        if model.__tablename__ in existing:
            model.__table__.drop(bind=bind)
