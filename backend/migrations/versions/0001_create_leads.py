"""Create initial WEBNEXA lead intake table."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision = "0001_create_leads"
down_revision = None
branch_labels = None
depends_on = None
def upgrade() -> None:
    op.create_table("leads", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("name", sa.String(120), nullable=False), sa.Column("contact", sa.String(180), nullable=False), sa.Column("service", sa.String(100)), sa.Column("brief", sa.Text()), sa.Column("preferred_locale", sa.String(2), nullable=False, server_default="uz"), sa.Column("source", sa.String(40), nullable=False, server_default="website"), sa.Column("status", sa.String(24), nullable=False, server_default="new"), sa.Column("consent_at", sa.DateTime(timezone=True), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_leads_created_at", "leads", ["created_at"])
def downgrade() -> None:
    op.drop_index("ix_leads_created_at", table_name="leads")
    op.drop_table("leads")
