"""Add CRM clients, lead ownership and activity timeline."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_crm_core"
down_revision = "0002_create_users"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("clients",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("company", sa.String(180), nullable=True),
        sa.Column("email", sa.String(254), nullable=True),
        sa.Column("phone", sa.String(40), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_clients_name", "clients", ["name"])
    op.create_index("ix_clients_email", "clients", ["email"])
    op.create_index("ix_clients_phone", "clients", ["phone"])
    op.add_column("leads", sa.Column("assigned_to", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column("leads", sa.Column("client_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key("fk_leads_assigned_to_users", "leads", "users", ["assigned_to"], ["id"], ondelete="SET NULL")
    op.create_foreign_key("fk_leads_client_id_clients", "leads", "clients", ["client_id"], ["id"], ondelete="SET NULL")
    op.create_index("ix_leads_assigned_to", "leads", ["assigned_to"])
    op.create_index("ix_leads_client_id", "leads", ["client_id"])
    op.create_table("crm_activities",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("activity_type", sa.String(32), nullable=False, server_default="note"),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["actor_id"], ["users.id"], ondelete="RESTRICT"))
    op.create_index("ix_crm_activities_lead_id", "crm_activities", ["lead_id"])
    op.create_index("ix_crm_activities_client_id", "crm_activities", ["client_id"])
    op.create_index("ix_crm_activities_actor_id", "crm_activities", ["actor_id"])

def downgrade() -> None:
    op.drop_index("ix_crm_activities_actor_id", table_name="crm_activities")
    op.drop_index("ix_crm_activities_client_id", table_name="crm_activities")
    op.drop_index("ix_crm_activities_lead_id", table_name="crm_activities")
    op.drop_table("crm_activities")
    op.drop_index("ix_leads_client_id", table_name="leads")
    op.drop_index("ix_leads_assigned_to", table_name="leads")
    op.drop_constraint("fk_leads_client_id_clients", "leads", type_="foreignkey")
    op.drop_constraint("fk_leads_assigned_to_users", "leads", type_="foreignkey")
    op.drop_column("leads", "client_id")
    op.drop_column("leads", "assigned_to")
    op.drop_index("ix_clients_phone", table_name="clients")
    op.drop_index("ix_clients_email", table_name="clients")
    op.drop_index("ix_clients_name", table_name="clients")
    op.drop_table("clients")
