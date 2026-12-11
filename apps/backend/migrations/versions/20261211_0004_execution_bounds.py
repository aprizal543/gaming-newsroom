"""Bound intervals and retry attempts at the database boundary.

Revision ID: 20261211_0004
Revises: 20261211_0003
"""

from collections.abc import Sequence

from alembic import op

revision: str = "20261211_0004"
down_revision: str | None = "20261211_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None
SCHEMA = "gaming_newsroom"


def upgrade() -> None:
    op.create_check_constraint(
        "ck_workflow_schedules_interval_bounds",
        "workflow_schedules",
        "interval_seconds IS NULL OR interval_seconds BETWEEN 1 AND 86400",
        schema=SCHEMA,
    )
    op.create_check_constraint(
        "ck_workflow_runs_attempts_maximum",
        "workflow_runs",
        "max_attempts <= 5",
        schema=SCHEMA,
    )


def downgrade() -> None:
    op.drop_constraint("ck_workflow_runs_attempts_maximum", "workflow_runs", schema=SCHEMA)
    op.drop_constraint("ck_workflow_schedules_interval_bounds", "workflow_schedules", schema=SCHEMA)
