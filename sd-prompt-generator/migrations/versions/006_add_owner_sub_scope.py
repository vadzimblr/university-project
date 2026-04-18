"""add owner_sub columns for user scoping

Revision ID: 006
Revises: facfdc61a38b
Create Date: 2026-04-18 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "006"
down_revision = "facfdc61a38b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "stories",
        sa.Column("owner_sub", sa.String(length=255), nullable=False, server_default="anonymous"),
    )
    op.create_index(op.f("ix_stories_owner_sub"), "stories", ["owner_sub"], unique=False)

    op.add_column(
        "inbox_events",
        sa.Column("owner_sub", sa.String(length=255), nullable=False, server_default="anonymous"),
    )
    op.create_index(op.f("ix_inbox_events_owner_sub"), "inbox_events", ["owner_sub"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_inbox_events_owner_sub"), table_name="inbox_events")
    op.drop_column("inbox_events", "owner_sub")

    op.drop_index(op.f("ix_stories_owner_sub"), table_name="stories")
    op.drop_column("stories", "owner_sub")
