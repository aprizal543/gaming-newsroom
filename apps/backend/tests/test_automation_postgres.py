import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, delete, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.modules.automation.engine import (
    RetryableWorkflowError,
    claim_one,
    dispatch_due_schedules,
    execute_claim,
    release_worker_singleton_lock,
    try_worker_singleton_lock,
    worker_once,
)
from app.modules.automation.models import (
    ExecutionEvent,
    RuntimeHeartbeat,
    TaskRun,
    WorkflowAttempt,
    WorkflowDefinition,
    WorkflowRun,
    WorkflowSchedule,
)


@pytest.fixture
def project_engine():
    settings = get_settings()
    if settings.database_url is None:
        pytest.skip("DATABASE_URL not configured; live PostgreSQL concurrency check unavailable")
    engine = create_engine(settings.database_url.get_secret_value(), pool_size=4)
    with engine.connect() as conn:
        identity = conn.execute(text("select current_user, current_database()")).one()
        if identity != ("gaming_newsroom_app", "gaming_newsroom_db"):
            engine.dispose()
            pytest.skip("Configured database is not the isolated project app identity")
    yield engine
    engine.dispose()


def test_concurrent_schedulers_dispatch_one_coalesced_occurrence(project_engine) -> None:
    schedule_id = uuid.uuid4()
    start = datetime.now(UTC) - timedelta(seconds=30)
    with Session(project_engine) as session, session.begin():
        assert session.get(WorkflowDefinition, "WF-00") is not None
        session.add(
            WorkflowSchedule(
                id=schedule_id,
                workflow_id="WF-00",
                trigger_type="interval",
                interval_seconds=5,
                is_enabled=True,
                next_run_at=start,
            )
        )

    try:
        barrier = threading.Barrier(2)

        def dispatch(worker: str) -> int:
            barrier.wait(timeout=5)
            return dispatch_due_schedules(project_engine, worker)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(dispatch, ("test-scheduler-a", "test-scheduler-b")))
        with Session(project_engine) as session:
            runs = session.scalars(
                select(WorkflowRun).where(WorkflowRun.schedule_id == schedule_id)
            ).all()
            schedule = session.get(WorkflowSchedule, schedule_id)
            assert sum(results) == 1
            assert len(runs) == 1
            assert runs[0].schedule_occurrence == start
            assert schedule is not None and schedule.next_run_at > datetime.now(UTC)

        run_id = runs[0].id
        claim_barrier = threading.Barrier(2)

        def claim(worker: str):
            claim_barrier.wait(timeout=5)
            return claim_one(project_engine, worker)

        with ThreadPoolExecutor(max_workers=2) as pool:
            claims = list(pool.map(claim, ("test-worker-a", "test-worker-b")))
        assert sum(item is not None for item in claims) == 1
        assert claims[0] is None or claims[1] is None
        with Session(project_engine) as session:
            run = session.get(WorkflowRun, run_id)
            assert run is not None and run.status == "RUNNING"
            assert run.fence_token == 1
    finally:
        with Session(project_engine) as session, session.begin():
            run_ids = select(WorkflowRun.id).where(WorkflowRun.schedule_id == schedule_id)
            session.execute(
                delete(ExecutionEvent).where(ExecutionEvent.workflow_run_id.in_(run_ids))
            )
            session.execute(
                delete(WorkflowAttempt).where(WorkflowAttempt.workflow_run_id.in_(run_ids))
            )
            session.execute(delete(WorkflowRun).where(WorkflowRun.schedule_id == schedule_id))
            session.execute(delete(WorkflowSchedule).where(WorkflowSchedule.id == schedule_id))
            session.execute(
                delete(RuntimeHeartbeat).where(
                    RuntimeHeartbeat.component_id.in_(["test-scheduler-a", "test-scheduler-b"])
                )
            )


def test_worker_persists_bounded_transient_retry(project_engine, monkeypatch) -> None:
    from app.modules.automation import engine as automation_engine

    run_id = uuid.uuid4()
    worker_id = f"test-retry-worker:{uuid.uuid4().hex[:8]}"
    with Session(project_engine) as session, session.begin():
        run = WorkflowRun(
            id=run_id,
            workflow_id="WF-00",
            status="PENDING",
            trigger_type="manual",
            idempotency_key=f"retry-{uuid.uuid4()}",
            max_attempts=2,
            correlation_id=uuid.uuid4().hex,
        )
        session.add(run)

    def transient_failure():
        raise RetryableWorkflowError("health_transport")

    monkeypatch.setitem(automation_engine.WORKFLOW_HANDLERS, "WF-00", transient_failure)
    try:
        assert worker_once(project_engine, worker_id)
        with Session(project_engine) as session, session.begin():
            run = session.get(WorkflowRun, run_id)
            assert run is not None and run.status == "RETRY_WAIT"
            assert run.attempt_count == 1
            run.available_at = session.scalar(select(func.now())) - timedelta(seconds=1)

        assert worker_once(project_engine, worker_id)
        with Session(project_engine) as session:
            run = session.get(WorkflowRun, run_id)
            attempts = session.scalars(
                select(WorkflowAttempt)
                .where(WorkflowAttempt.workflow_run_id == run_id)
                .order_by(WorkflowAttempt.attempt_number)
            ).all()
            assert run is not None and run.status == "FAILED"
            assert run.attempt_count == 2
            assert [attempt.status for attempt in attempts] == ["RETRY_WAIT", "FAILED"]
    finally:
        with Session(project_engine) as session, session.begin():
            session.execute(delete(ExecutionEvent).where(ExecutionEvent.workflow_run_id == run_id))
            session.execute(delete(TaskRun).where(TaskRun.workflow_run_id == run_id))
            session.execute(
                delete(WorkflowAttempt).where(WorkflowAttempt.workflow_run_id == run_id)
            )
            session.execute(delete(WorkflowRun).where(WorkflowRun.id == run_id))
            session.execute(
                delete(RuntimeHeartbeat).where(RuntimeHeartbeat.component_id == worker_id)
            )


def test_worker_persists_each_health_task_outcome(project_engine, monkeypatch) -> None:
    from app.modules.automation import engine as automation_engine

    run_id = uuid.uuid4()
    worker_id = f"test-task-outcome-worker:{uuid.uuid4().hex[:8]}"
    with Session(project_engine) as session, session.begin():
        session.add(
            WorkflowRun(
                id=run_id,
                workflow_id="WF-00",
                status="PENDING",
                trigger_type="manual",
                idempotency_key=f"task-outcome-{uuid.uuid4()}",
                max_attempts=2,
                correlation_id=uuid.uuid4().hex,
            )
        )

    monkeypatch.setitem(
        automation_engine.WORKFLOW_HANDLERS,
        "WF-00",
        lambda: {
            "status": "FAILED",
            "steps": [
                {"step": "health/live", "status": "SUCCEEDED", "http_status": 200},
                {
                    "step": "health/ready",
                    "status": "FAILED",
                    "http_status": 503,
                    "error_category": "readiness_not_ready",
                    "retryable": False,
                },
            ],
        },
    )
    try:
        assert worker_once(project_engine, worker_id)
        with Session(project_engine) as session:
            run = session.get(WorkflowRun, run_id)
            tasks = session.scalars(
                select(TaskRun).where(TaskRun.workflow_run_id == run_id).order_by(TaskRun.task_id)
            ).all()
            assert run is not None and run.status == "FAILED"
            assert [(task.task_id, task.status) for task in tasks] == [
                ("health/live", "SUCCEEDED"),
                ("health/ready", "FAILED"),
            ]
            assert tasks[1].error_category == "readiness_not_ready"
    finally:
        with Session(project_engine) as session, session.begin():
            session.execute(delete(ExecutionEvent).where(ExecutionEvent.workflow_run_id == run_id))
            session.execute(delete(TaskRun).where(TaskRun.workflow_run_id == run_id))
            session.execute(
                delete(WorkflowAttempt).where(WorkflowAttempt.workflow_run_id == run_id)
            )
            session.execute(delete(WorkflowRun).where(WorkflowRun.id == run_id))
            session.execute(
                delete(RuntimeHeartbeat).where(RuntimeHeartbeat.component_id == worker_id)
            )


def test_expired_lease_fences_stale_worker_completion(project_engine, monkeypatch) -> None:
    from app.modules.automation import engine as automation_engine

    run_id = uuid.uuid4()
    first_worker = f"test-expired-a:{uuid.uuid4().hex[:8]}"
    next_worker = f"test-expired-b:{uuid.uuid4().hex[:8]}"
    with Session(project_engine) as session, session.begin():
        session.add(
            WorkflowRun(
                id=run_id,
                workflow_id="WF-00",
                status="PENDING",
                trigger_type="manual",
                idempotency_key=f"lease-{uuid.uuid4()}",
                max_attempts=3,
                correlation_id=uuid.uuid4().hex,
            )
        )
    try:
        first = claim_one(project_engine, first_worker)
        assert first is not None
        with Session(project_engine) as session, session.begin():
            run = session.get(WorkflowRun, run_id)
            assert run is not None
            run.lease_expires_at = session.scalar(select(func.now())) - timedelta(seconds=1)
        second = claim_one(project_engine, next_worker)
        assert second is not None and second.fence_token > first.fence_token
        monkeypatch.setitem(automation_engine.WORKFLOW_HANDLERS, "WF-00", lambda: {"steps": []})
        assert execute_claim(project_engine, first_worker, first) is False
        with Session(project_engine) as session:
            run = session.get(WorkflowRun, run_id)
            assert run is not None and run.status == "RUNNING"
            assert run.lease_owner == next_worker and run.fence_token == second.fence_token
    finally:
        with Session(project_engine) as session, session.begin():
            ids = select(WorkflowRun.id).where(WorkflowRun.id == run_id)
            session.execute(delete(ExecutionEvent).where(ExecutionEvent.workflow_run_id.in_(ids)))
            session.execute(delete(TaskRun).where(TaskRun.workflow_run_id.in_(ids)))
            session.execute(delete(WorkflowAttempt).where(WorkflowAttempt.workflow_run_id.in_(ids)))
            session.execute(delete(WorkflowRun).where(WorkflowRun.id == run_id))
            session.execute(
                delete(RuntimeHeartbeat).where(
                    RuntimeHeartbeat.component_id.in_([first_worker, next_worker])
                )
            )


def test_worker_singleton_lock_limits_runtime_to_one_process(project_engine) -> None:
    with project_engine.connect() as first, project_engine.connect() as second:
        assert try_worker_singleton_lock(first)
        first.commit()
        assert not try_worker_singleton_lock(second)
        second.commit()
        release_worker_singleton_lock(first)
        assert try_worker_singleton_lock(second)
        release_worker_singleton_lock(second)


def test_database_bounds_schedule_intervals_and_retry_attempts(project_engine) -> None:
    bad_schedule_id = uuid.uuid4()
    bad_run_id = uuid.uuid4()
    with Session(project_engine) as session:
        session.add(
            WorkflowSchedule(
                id=bad_schedule_id,
                workflow_id="WF-00",
                trigger_type="interval",
                interval_seconds=86_401,
                is_enabled=False,
            )
        )
        with pytest.raises(IntegrityError):
            session.flush()
        session.rollback()
    with Session(project_engine) as session:
        session.add(
            WorkflowRun(
                id=bad_run_id,
                workflow_id="WF-00",
                status="PENDING",
                trigger_type="manual",
                idempotency_key=f"invalid-attempt-{uuid.uuid4()}",
                max_attempts=6,
                correlation_id=uuid.uuid4().hex,
            )
        )
        with pytest.raises(IntegrityError):
            session.flush()
        session.rollback()
