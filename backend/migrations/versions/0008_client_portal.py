"""Add client portal linkage and project comments."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0008_client_portal"
down_revision = "0007_contracts_work_orders"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("users", sa.Column("client_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key("fk_users_client_id_clients", "users", "clients", ["client_id"], ["id"], ondelete="RESTRICT")
    op.create_index("ix_users_client_id", "users", ["client_id"])
    op.create_table(
        "portal_comments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("author_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_portal_comments_project_id", "portal_comments", ["project_id"])
    op.create_index("ix_portal_comments_author_id", "portal_comments", ["author_id"])

def downgrade() -> None:
    op.drop_index("ix_portal_comments_author_id", table_name="portal_comments")
    op.drop_index("ix_portal_comments_project_id", table_name="portal_comments")
    op.drop_table("portal_comments")
    op.drop_index("ix_users_client_id", table_name="users")
    op.drop_constraint("fk_users_client_id_clients", "users", type_="foreignkey")
    op.drop_column("users", "client_id")
