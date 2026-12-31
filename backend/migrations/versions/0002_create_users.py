"""Create team users table."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision="0002_create_users"; down_revision="0001_create_leads"; branch_labels=None; depends_on=None
def upgrade() -> None:
    op.create_table("users",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),sa.Column("username",sa.String(80),nullable=False,unique=True),sa.Column("email",sa.String(254),nullable=False,unique=True),sa.Column("full_name",sa.String(160),nullable=False),sa.Column("hashed_password",sa.String(255),nullable=False),sa.Column("role",sa.String(32),nullable=False,server_default="sales"),sa.Column("is_active",sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column("is_superuser",sa.Boolean(),nullable=False,server_default=sa.false()),sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    op.create_index("ix_users_username","users",["username"],unique=True); op.create_index("ix_users_email","users",["email"],unique=True)
def downgrade() -> None:
    op.drop_index("ix_users_email",table_name="users"); op.drop_index("ix_users_username",table_name="users"); op.drop_table("users")
