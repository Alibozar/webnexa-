"""Create durable operational posting idempotency registry."""
from alembic import op
from sqlalchemy import inspect
from app.models import OperationalPosting

revision = "0011_operational_posting_idempotency"
down_revision = "0010_receivables_payables"
branch_labels = None
depends_on = None

def upgrade():
    if OperationalPosting.__tablename__ not in set(inspect(op.get_bind()).get_table_names()):
        OperationalPosting.__table__.create(bind=op.get_bind())

def downgrade():
    if OperationalPosting.__tablename__ in set(inspect(op.get_bind()).get_table_names()):
        OperationalPosting.__table__.drop(bind=op.get_bind())
