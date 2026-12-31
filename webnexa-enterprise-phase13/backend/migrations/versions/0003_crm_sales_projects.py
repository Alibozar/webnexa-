"""Create CRM sales and project management tables."""
from alembic import op
from sqlalchemy import inspect
from app.models import CRMClient, CRMDeal, CRMProject, CRMTask

revision = "0003_crm_sales_projects"
down_revision = "0002_admin_users"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for model in (CRMClient, CRMDeal, CRMProject, CRMTask):
        if model.__tablename__ not in existing:
            model.__table__.create(bind=bind)


def downgrade():
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names())
    for model in (CRMTask, CRMProject, CRMDeal, CRMClient):
        if model.__tablename__ in existing:
            model.__table__.drop(bind=bind)
