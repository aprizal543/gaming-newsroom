"""Add durable workflow, schedule, run, task and event metadata.

Revision ID: 20261211_0002
Revises: 20261211_0001
Create Date: 2026-12-11
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261211_0002"
down_revision: str | None = "20261211_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SCHEMA = "gaming_newsroom"


def upgrade() -> None:
    op.create_table(
        "workflow_definitions",
        sa.Column("workflow_id", sa.String(64), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        schema=SCHEMA,
    )
    op.create_table(
        "workflow_schedules",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("workflow_id", sa.String(64), nullable=False),
        sa.Column("trigger_type", sa.String(16), nullable=False),
        sa.Column("cron_expression", sa.String(120)),
        sa.Column("interval_seconds", sa.Integer()),
        sa.Column("timezone", sa.String(64), nullable=False, server_default="Asia/Jakarta"),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("next_run_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "trigger_type IN ('interval', 'cron')", name="ck_workflow_schedules_trigger_type"
        ),
        sa.CheckConstraint(
            "interval_seconds IS NULL OR interval_seconds > 0",
            name="ck_workflow_schedules_interval_positive",
        ),
        sa.ForeignKeyConstraint(
            ["workflow_id"],
            [f"{SCHEMA}.workflow_definitions.workflow_id"],
            name="fk_workflow_schedules_workflow_id_workflow_definitions",
        ),
        schema=SCHEMA,
    )
    op.create_index(
        "ix_workflow_schedules_workflow_id", "workflow_schedules", ["workflow_id"], schema=SCHEMA
    )
    op.create_table(
        "workflow_runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("workflow_id", sa.String(64), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="PENDING"),
        sa.Column("trigger_type", sa.String(16), nullable=False),
        sa.Column("idempotency_key", sa.String(160), nullable=False),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("scheduled_at", sa.DateTime(timezone=True)),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("error_category", sa.String(48)),
        sa.Column("sanitized_error", sa.Text()),
        sa.Column("correlation_id", sa.String(64), nullable=False),
        sa.Column("lease_owner", sa.String(128)),
        sa.Column("lease_expires_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "status IN ('PENDING', 'RUNNING', 'RETRY_WAIT', 'WAITING_REVIEW', "
            "'SUCCEEDED', 'FAILED', 'CANCELLED')",
            name="ck_workflow_runs_status",
        ),
        sa.CheckConstraint(
            "attempt_count >= 0 AND max_attempts >= 1", name="ck_workflow_runs_attempt_bounds"
        ),
        sa.UniqueConstraint("workflow_id", "idempotency_key", name="uq_workflow_runs_idempotency"),
        sa.ForeignKeyConstraint(
            ["workflow_id"],
            [f"{SCHEMA}.workflow_definitions.workflow_id"],
            name="fk_workflow_runs_workflow_id_workflow_definitions",
        ),
        schema=SCHEMA,
    )
    op.create_index(
        "ix_workflow_runs_status_created_at",
        "workflow_runs",
        ["status", "created_at"],
        schema=SCHEMA,
    )
    op.create_index(
        "ix_workflow_runs_workflow_created_at",
        "workflow_runs",
        ["workflow_id", "created_at"],
        schema=SCHEMA,
    )
    op.create_table(
        "task_runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("workflow_run_id", sa.Uuid(), nullable=False),
        sa.Column("task_id", sa.String(96), nullable=False),
        sa.Column("task_name", sa.String(160), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="PENDING"),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("error_category", sa.String(48)),
        sa.Column("sanitized_error", sa.Text()),
        sa.Column("result_summary", sa.JSON()),
        sa.CheckConstraint(
            "status IN ('PENDING', 'RUNNING', 'RETRY_WAIT', 'SUCCEEDED', 'FAILED', 'CANCELLED')",
            name="ck_task_runs_status",
        ),
        sa.CheckConstraint("attempt_count >= 0", name="ck_task_runs_attempt_nonnegative"),
        sa.UniqueConstraint("workflow_run_id", "task_id", name="uq_task_runs_task"),
        sa.ForeignKeyConstraint(
            ["workflow_run_id"],
            [f"{SCHEMA}.workflow_runs.id"],
            name="fk_task_runs_workflow_run_id_workflow_runs",
        ),
        schema=SCHEMA,
    )
    op.create_index(
        "ix_task_runs_run_status", "task_runs", ["workflow_run_id", "status"], schema=SCHEMA
    )
    op.create_table(
        "execution_events",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("workflow_run_id", sa.Uuid(), nullable=False),
        sa.Column("task_run_id", sa.Uuid()),
        sa.Column("event_type", sa.String(48), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("details", sa.JSON()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.ForeignKeyConstraint(
            ["workflow_run_id"],
            [f"{SCHEMA}.workflow_runs.id"],
            name="fk_execution_events_workflow_run_id_workflow_runs",
        ),
        sa.ForeignKeyConstraint(
            ["task_run_id"],
            [f"{SCHEMA}.task_runs.id"],
            name="fk_execution_events_task_run_id_task_runs",
        ),
        schema=SCHEMA,
    )
    op.create_index(
        "ix_execution_events_run_created_at",
        "execution_events",
        ["workflow_run_id", "created_at"],
        schema=SCHEMA,
    )
    workflows = sa.table(
        "workflow_definitions",
        sa.column("workflow_id", sa.String),
        sa.column("name", sa.String),
        sa.column("description", sa.Text),
        sa.column("version", sa.Integer),
        sa.column("is_enabled", sa.Boolean),
        schema=SCHEMA,
    )
    op.bulk_insert(
        workflows,
        [
            {
                "workflow_id": "WF-00",
                "name": "System health check",
                "description": "Check FastAPI liveness and readiness endpoints.",
                "version": 1,
                "is_enabled": True,
            }
        ],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_execution_events_run_created_at", table_name="execution_events", schema=SCHEMA
    )
    op.drop_table("execution_events", schema=SCHEMA)
    op.drop_index("ix_task_runs_run_status", table_name="task_runs", schema=SCHEMA)
    op.drop_table("task_runs", schema=SCHEMA)
    op.drop_index("ix_workflow_runs_workflow_created_at", table_name="workflow_runs", schema=SCHEMA)
    op.drop_index("ix_workflow_runs_status_created_at", table_name="workflow_runs", schema=SCHEMA)
    op.drop_table("workflow_runs", schema=SCHEMA)
    op.drop_index(
        "ix_workflow_schedules_workflow_id", table_name="workflow_schedules", schema=SCHEMA
    )
    op.drop_table("workflow_schedules", schema=SCHEMA)
    op.drop_table("workflow_definitions", schema=SCHEMA)
