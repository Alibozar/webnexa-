"""Add workflow automation and notification outbox."""
from alembic import op
from sqlalchemy import inspect, Column, Integer
from app.models import NotificationOutbox, WorkflowEvent

revision = "0005_operations_automation"
down_revision = "0004_commercial_finance"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if "leads" in inspector.get_table_names():
        columns = {c["name"] for c in inspector.get_columns("leads")}
        if "crm_client_id" not in columns:
            op.add_column("leads", Column("crm_client_id", Integer(), nullable=True))
            op.create_index("ix_leads_crm_client_id", "leads", ["crm_client_id"])
    existing = set(inspect(bind).get_table_names())
    for model in (NotificationOutbox, WorkflowEvent):
        if model.__tablename__ not in existing:
            model.__table__.create(bind=bind)


def downgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for name in ("workflow_events", "notification_outbox"):
        if name in existing:
            op.drop_table(name)
    if "leads" in existing:
        columns = {c["name"] for c in inspect(bind).get_columns("leads")}
        if "crm_client_id" in columns:
            op.drop_index("ix_leads_crm_client_id", table_name="leads")
            op.drop_column("leads", "crm_client_id")
