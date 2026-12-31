"""Ensure admin_users table exists for individual staff accounts."""
from alembic import op
from sqlalchemy import inspect
from app.models import AdminUser

revision = "0002_admin_users"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    if not inspect(bind).has_table(AdminUser.__tablename__):
        AdminUser.__table__.create(bind=bind)


def downgrade():
    bind = op.get_bind()
    if inspect(bind).has_table(AdminUser.__tablename__):
        AdminUser.__table__.drop(bind=bind)
