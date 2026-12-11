"""Add durable schedule occurrences, fenced attempts, and runtime heartbeats.

Revision ID: 20261211_0003
Revises: 20261211_0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261211_0003"
down_revision: str | None = "20261211_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None
SCHEMA = "gaming_newsroom"


def upgrade() -> None:
    op.add_column("workflow_runs", sa.Column("schedule_id", sa.Uuid()), schema=SCHEMA)
    op.add_column(
        "workflow_runs", sa.Column("schedule_occurrence", sa.DateTime(timezone=True)), schema=SCHEMA
    )
    op.add_column(
        "workflow_runs",
        sa.Column(
            "available_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        schema=SCHEMA,
    )
    op.add_column(
        "workflow_runs",
        sa.Column("fence_token", sa.Integer(), server_default="0", nullable=False),
        schema=SCHEMA,
    )
    op.add_column(
        "workflow_runs",
        sa.Column("cancel_requested", sa.Boolean(), server_default=sa.false(), nullable=False),
        schema=SCHEMA,
    )
    op.create_foreign_key(
        "fk_workflow_runs_schedule_id_workflow_schedules",
        "workflow_runs",
        "workflow_schedules",
        ["schedule_id"],
        ["id"],
        source_schema=SCHEMA,
        referent_schema=SCHEMA,
    )
    op.create_unique_constraint(
        "uq_schedule_occurrence",
        "workflow_runs",
        ["schedule_id", "schedule_occurrence"],
        schema=SCHEMA,
    )
    op.create_index(
        "ix_workflow_runs_claim",
        "workflow_runs",
        ["status", "available_at", "created_at"],
        schema=SCHEMA,
    )
    op.create_table(
        "workflow_attempts",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "workflow_run_id",
            sa.Uuid(),
            sa.ForeignKey(f"{SCHEMA}.workflow_runs.id"),
            nullable=False,
        ),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("worker_id", sa.String(128), nullable=False),
        sa.Column("fence_token", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("error_category", sa.String(48)),
        sa.Column("sanitized_error", sa.Text()),
        sa.UniqueConstraint("workflow_run_id", "attempt_number", name="uq_workflow_attempt_number"),
        sa.CheckConstraint("attempt_number >= 1", name="ck_workflow_attempt_number"),
        sa.CheckConstraint(
            "status IN ('RUNNING','SUCCEEDED','RETRY_WAIT','FAILED','CANCELLED')",
            name="ck_workflow_attempt_status",
        ),
        schema=SCHEMA,
    )
    op.create_index(
        "ix_workflow_attempts_run",
        "workflow_attempts",
        ["workflow_run_id", "attempt_number"],
        schema=SCHEMA,
    )
    op.create_table(
        "runtime_heartbeats",
        sa.Column("component_id", sa.String(128), primary_key=True),
        sa.Column("component_type", sa.String(16), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_success_at", sa.DateTime(timezone=True)),
        sa.Column("active_run_id", sa.Uuid()),
        sa.Column("details", sa.JSON()),
        sa.CheckConstraint(
            "component_type IN ('scheduler','worker')", name="ck_runtime_heartbeat_component"
        ),
        schema=SCHEMA,
    )


def downgrade() -> None:
    op.drop_table("runtime_heartbeats", schema=SCHEMA)
    op.drop_index("ix_workflow_attempts_run", table_name="workflow_attempts", schema=SCHEMA)
    op.drop_table("workflow_attempts", schema=SCHEMA)
    op.drop_index("ix_workflow_runs_claim", table_name="workflow_runs", schema=SCHEMA)
    op.drop_constraint("uq_schedule_occurrence", "workflow_runs", schema=SCHEMA)
    op.drop_constraint(
        "fk_workflow_runs_schedule_id_workflow_schedules", "workflow_runs", schema=SCHEMA
    )
    for column in (
        "cancel_requested",
        "fence_token",
        "available_at",
        "schedule_occurrence",
        "schedule_id",
    ):
        op.drop_column("workflow_runs", column, schema=SCHEMA)
