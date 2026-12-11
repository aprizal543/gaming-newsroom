from app.db.base import Base
from app.modules.automation import models as automation_models


def test_automation_tables_are_scoped_to_project_schema() -> None:
    assert automation_models.WorkflowRun.__table__.schema == "gaming_newsroom"
    assert set(Base.metadata.tables) >= {
        "gaming_newsroom.workflow_definitions",
        "gaming_newsroom.workflow_schedules",
        "gaming_newsroom.workflow_runs",
        "gaming_newsroom.task_runs",
        "gaming_newsroom.execution_events",
    }


def test_workflow_run_has_database_idempotency_and_lease_fields() -> None:
    table = automation_models.WorkflowRun.__table__
    constraints = {constraint.name for constraint in table.constraints}
    columns = set(table.columns.keys())

    assert "uq_workflow_runs_idempotency" in constraints
    assert {"lease_owner", "lease_expires_at", "correlation_id"} <= columns
