"""resize embedding vector to 1024 for voyage-3.5-lite

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-28

"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Safe because chunks is still empty. Changing a vector column's size on a
    # table that already holds data would need the rows re-embedded first.
    op.execute("ALTER TABLE chunks ALTER COLUMN embedding TYPE vector(1024)")


def downgrade() -> None:
    op.execute("ALTER TABLE chunks ALTER COLUMN embedding TYPE vector(1536)")