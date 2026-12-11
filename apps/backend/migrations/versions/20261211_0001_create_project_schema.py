"""Create the project-owned application schema.

Revision ID: 20261211_0001
Revises:
Create Date: 2026-12-11
"""

from collections.abc import Sequence

from alembic import op

revision: str = "20261211_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # The schema is provisioned by the authorized database administrator.
    # The runtime migration role intentionally has no database CREATE privilege.
    pass


def downgrade() -> None:
    op.execute("DROP SCHEMA gaming_newsroom")
