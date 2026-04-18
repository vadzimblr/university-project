"""add owner_sub to documents

Revision ID: 004
Revises: 003
Create Date: 2026-04-18 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "documents",
        sa.Column("owner_sub", sa.String(length=255), nullable=False, server_default="anonymous"),
    )
    op.create_index(op.f("ix_documents_owner_sub"), "documents", ["owner_sub"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_documents_owner_sub"), table_name="documents")
    op.drop_column("documents", "owner_sub")
