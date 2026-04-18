"""add owner_sub columns for user scoping

Revision ID: f3b2b0b2f2cd
Revises: 2e095532aaa0
Create Date: 2026-04-18 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "f3b2b0b2f2cd"
down_revision = "2e095532aaa0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "generated_images",
        sa.Column("owner_sub", sa.String(length=255), nullable=False, server_default="anonymous"),
    )
    op.create_index(op.f("ix_generated_images_owner_sub"), "generated_images", ["owner_sub"], unique=False)
    op.create_index(
        "ix_generated_images_owner_story_scene",
        "generated_images",
        ["owner_sub", "story_uuid", "scene_number"],
        unique=False,
    )

    op.add_column(
        "inbox_events",
        sa.Column("owner_sub", sa.String(length=255), nullable=False, server_default="anonymous"),
    )
    op.create_index(op.f("ix_inbox_events_owner_sub"), "inbox_events", ["owner_sub"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_inbox_events_owner_sub"), table_name="inbox_events")
    op.drop_column("inbox_events", "owner_sub")

    op.drop_index("ix_generated_images_owner_story_scene", table_name="generated_images")
    op.drop_index(op.f("ix_generated_images_owner_sub"), table_name="generated_images")
    op.drop_column("generated_images", "owner_sub")
