from __future__ import annotations

import json
import logging
import random
import socket
import time
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import Engine, func, select, text, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.automation.models import (
    ExecutionEvent,
    RuntimeHeartbeat,
    TaskRun,
    WorkflowAttempt,
    WorkflowRun,
    WorkflowSchedule,
)
from app.modules.automation.retry import retry_delay_seconds
from app.modules.automation.scheduling import coalesced_occurrence

LOGGER = logging.getLogger("gaming_newsroom.automation")
LEASE_SECONDS = 90
MAX_ATTEMPTS = 3
WORKER_LOCK_KEY = 7_419_206_112


class RetryableWorkflowError(RuntimeError):
    """A transient failure that is safe for the bounded worker retry policy."""


class PermanentWorkflowError(RuntimeError):
    """A health response/contract failure that should not be retried automatically."""


@dataclass(frozen=True)
class Claim:
    run_id: uuid.UUID
    workflow_id: str
    attempt_number: int
    fence_token: int


def _heartbeat(
    session: Session,
    component_id: str,
    component_type: str,
    *,
    succeeded: bool = False,
    active_run_id: uuid.UUID | None = None,
) -> None:
    now = session.scalar(select(func.now()))
    statement = insert(RuntimeHeartbeat).values(
        component_id=component_id,
        component_type=component_type,
        last_seen_at=now,
        last_success_at=now if succeeded else None,
        active_run_id=active_run_id,
    )
    update_values: dict[str, Any] = {
        "component_type": component_type,
        "last_seen_at": now,
        "active_run_id": active_run_id,
    }
    if succeeded:
        update_values["last_success_at"] = now
    session.execute(
        statement.on_conflict_do_update(index_elements=["component_id"], set_=update_values)
    )


def dispatch_due_schedules(engine: Engine, scheduler_id: str) -> int:
    """Atomically coalesce and dispatch at most one due occurrence per schedule."""
    dispatched = 0
    with Session(engine) as session, session.begin():
        now = session.scalar(select(func.now()))
        schedules = session.scalars(
            select(WorkflowSchedule)
            .where(
                WorkflowSchedule.is_enabled.is_(True),
                WorkflowSchedule.trigger_type == "interval",
                WorkflowSchedule.interval_seconds.is_not(None),
                WorkflowSchedule.next_run_at <= now,
            )
            .order_by(WorkflowSchedule.next_run_at)
            .limit(100)
            .with_for_update(skip_locked=True)
        ).all()
        for schedule in schedules:
            if schedule.next_run_at is None or schedule.interval_seconds is None:
                continue
            occurrence, next_due = coalesced_occurrence(
                schedule.next_run_at, schedule.interval_seconds, now
            )
            key = f"schedule:{schedule.id}:{occurrence.isoformat()}"
            result = session.execute(
                insert(WorkflowRun)
                .values(
                    workflow_id=schedule.workflow_id,
                    status="PENDING",
                    trigger_type="scheduled",
                    idempotency_key=key,
                    max_attempts=MAX_ATTEMPTS,
                    scheduled_at=occurrence,
                    schedule_id=schedule.id,
                    schedule_occurrence=occurrence,
                    available_at=now,
                    correlation_id=uuid.uuid4().hex,
                )
                .on_conflict_do_nothing(constraint="uq_schedule_occurrence")
                .returning(WorkflowRun.id)
            ).scalar_one_or_none()
            schedule.next_run_at = next_due
            schedule.updated_at = now
            if result is not None:
                dispatched += 1
                session.add(
                    ExecutionEvent(
                        workflow_run_id=result,
                        event_type="SCHEDULE_DISPATCHED",
                        message="Scheduled workflow run queued",
                        details={"schedule_id": str(schedule.id), "scheduler_id": scheduler_id},
                    )
                )
        _heartbeat(session, scheduler_id, "scheduler", succeeded=True)
    return dispatched


def _recover_expired(session: Session, now: datetime) -> None:
    expired = session.scalars(
        select(WorkflowRun)
        .where(WorkflowRun.status == "RUNNING", WorkflowRun.lease_expires_at < now)
        .order_by(WorkflowRun.lease_expires_at)
        .limit(100)
        .with_for_update(skip_locked=True)
    ).all()
    for run in expired:
        run.fence_token += 1
        run.lease_owner = None
        run.lease_expires_at = None
        if run.cancel_requested:
            run.status = "CANCELLED"
        else:
            run.status = "RETRY_WAIT" if run.attempt_count < run.max_attempts else "FAILED"
        run.available_at = now
        if run.status in {"FAILED", "CANCELLED"}:
            run.finished_at = now
        session.execute(
            update(WorkflowAttempt)
            .where(
                WorkflowAttempt.workflow_run_id == run.id,
                WorkflowAttempt.fence_token == run.fence_token - 1,
                WorkflowAttempt.status == "RUNNING",
            )
            .values(
                status="CANCELLED" if run.cancel_requested else "FAILED",
                finished_at=now,
                error_category="cancelled" if run.cancel_requested else "lease_expired",
                sanitized_error=(
                    "Workflow cancellation completed after worker lease expired"
                    if run.cancel_requested
                    else "Worker lease expired"
                ),
            )
        )
        session.add(
            ExecutionEvent(
                workflow_run_id=run.id,
                event_type="LEASE_EXPIRED",
                message="Expired worker lease recovered",
                details={"new_fence_token": run.fence_token},
            )
        )


def _claim(engine: Engine, worker_id: str, run_id: uuid.UUID | None = None) -> Claim | None:
    with Session(engine) as session, session.begin():
        now = session.scalar(select(func.now()))
        _recover_expired(session, now)
        run = session.scalar(
            select(WorkflowRun)
            .where(
                WorkflowRun.status.in_(["PENDING", "RETRY_WAIT"]),
                WorkflowRun.available_at <= now,
                WorkflowRun.cancel_requested.is_(False),
                *([WorkflowRun.id == run_id] if run_id is not None else []),
            )
            .order_by(WorkflowRun.available_at, WorkflowRun.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        _heartbeat(session, worker_id, "worker", active_run_id=run.id if run else None)
        if run is None:
            return None
        run.status = "RUNNING"
        run.attempt_count += 1
        run.fence_token += 1
        run.lease_owner = worker_id
        run.lease_expires_at = now + timedelta(seconds=LEASE_SECONDS)
        run.started_at = run.started_at or now
        attempt = WorkflowAttempt(
            workflow_run_id=run.id,
            attempt_number=run.attempt_count,
            status="RUNNING",
            worker_id=worker_id,
            fence_token=run.fence_token,
            started_at=now,
        )
        session.add(attempt)
        session.add(
            ExecutionEvent(
                workflow_run_id=run.id,
                event_type="RUN_CLAIMED",
                message="Worker claimed workflow run",
                details={
                    "worker_id": worker_id,
                    "fence_token": run.fence_token,
                    "attempt": run.attempt_count,
                },
            )
        )
        return Claim(run.id, run.workflow_id, run.attempt_count, run.fence_token)


def claim_one(engine: Engine, worker_id: str) -> Claim | None:
    return _claim(engine, worker_id)


def claim_run(engine: Engine, worker_id: str, run_id: uuid.UUID) -> Claim | None:
    """Claim a specific run; useful for supervised control and deterministic recovery checks."""
    return _claim(engine, worker_id, run_id)


def _run_wf00(timeout_seconds: float = 3.0) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for endpoint in ("health/live", "health/ready"):
        request = urllib.request.Request(
            f"http://127.0.0.1:8000/api/v1/{endpoint}", headers={"Accept": "application/json"}
        )
        started = time.monotonic()
        error_category: str | None = None
        retryable = False
        http_status: int | None = None
        try:
            with opener.open(request, timeout=timeout_seconds) as response:
                body = response.read(8192)
                status = response.status
                http_status = status
        except urllib.error.HTTPError as exc:
            http_status = exc.code
            body = exc.read(8192)
            if endpoint == "health/ready" and exc.code == 503:
                error_category = "readiness_not_ready"
            elif exc.code in {500, 502, 503, 504}:
                error_category = "health_http_transient"
                retryable = True
            else:
                error_category = "health_http_status"
        except (urllib.error.URLError, TimeoutError, OSError):
            body = b""
            error_category = "health_transport"
            retryable = True

        payload: Any = None
        if error_category is None:
            try:
                payload = json.loads(body)
            except (UnicodeDecodeError, json.JSONDecodeError):
                error_category = "health_response_schema"
        expected_status = "alive" if endpoint.endswith("/live") else "ready"
        if error_category is None and (
            status != 200
            or not isinstance(payload, dict)
            or payload.get("status") != expected_status
        ):
            error_category = "health_response_schema"
        if error_category is None and endpoint.endswith("/ready"):
            dependencies = payload.get("dependencies")
            if not isinstance(dependencies, dict):
                error_category = "health_response_schema"
            elif dependencies.get("database") != "ready":
                error_category = "readiness_not_ready"
        results.append(
            {
                "step": endpoint,
                "status": "FAILED" if error_category else "SUCCEEDED",
                "error_category": error_category,
                "retryable": retryable,
                "http_status": http_status,
                "duration_ms": round((time.monotonic() - started) * 1000),
            }
        )
    succeeded = all(step["status"] == "SUCCEEDED" for step in results)
    return {"status": "SUCCEEDED" if succeeded else "FAILED", "steps": results}


WORKFLOW_HANDLERS = {"WF-00": _run_wf00}


def execute_claim(engine: Engine, worker_id: str, claim: Claim) -> bool:
    started = time.monotonic()
    error: str | None = None
    retryable = False
    result: dict[str, Any] | None = None
    try:
        handler = WORKFLOW_HANDLERS.get(claim.workflow_id)
        if handler is None:
            raise ValueError("workflow_not_allowlisted")
        result = handler()
        if result.get("status") != "SUCCEEDED":
            failed_steps = [
                step for step in result.get("steps", []) if step.get("status") == "FAILED"
            ]
            error = (
                str(failed_steps[0].get("error_category") or "workflow_failed")
                if failed_steps
                else "workflow_failed"
            )
            retryable = bool(failed_steps) and all(
                step.get("retryable") is True for step in failed_steps
            )
    except RetryableWorkflowError as exc:
        error = str(exc)
        retryable = True
        LOGGER.warning(
            "workflow_attempt_failed",
            extra={"run_id": str(claim.run_id), "error_category": error},
        )
    except PermanentWorkflowError as exc:
        error = str(exc)
        LOGGER.warning(
            "workflow_attempt_failed",
            extra={"run_id": str(claim.run_id), "error_category": error},
        )
    except Exception as exc:  # Execution details are sanitized before persistence.
        error = "workflow_execution_failed"
        LOGGER.warning(
            "workflow_attempt_failed",
            extra={"run_id": str(claim.run_id), "error_type": type(exc).__name__},
        )
    elapsed_ms = round((time.monotonic() - started) * 1000)
    succeeded = error is None
    with Session(engine) as session, session.begin():
        now = session.scalar(select(func.now()))
        run = session.scalar(
            select(WorkflowRun).where(WorkflowRun.id == claim.run_id).with_for_update()
        )
        if (
            run is None
            or run.status != "RUNNING"
            or run.fence_token != claim.fence_token
            or run.lease_owner != worker_id
        ):
            return False
        attempt = session.scalar(
            select(WorkflowAttempt)
            .where(
                WorkflowAttempt.workflow_run_id == run.id,
                WorkflowAttempt.fence_token == claim.fence_token,
            )
            .with_for_update()
        )
        if attempt is None:
            return False
        attempt.finished_at = now
        run.lease_owner = None
        run.lease_expires_at = None
        heartbeat = session.get(RuntimeHeartbeat, worker_id)
        if heartbeat:
            heartbeat.active_run_id = None
            heartbeat.last_seen_at = now
            if succeeded:
                heartbeat.last_success_at = now
        if run.cancel_requested:
            run.status = "CANCELLED"
            attempt.status = "CANCELLED"
            run.finished_at = now
        elif succeeded:
            run.status = "SUCCEEDED"
            attempt.status = "SUCCEEDED"
            run.finished_at = now
        elif retryable and run.attempt_count < run.max_attempts:
            run.status = "RETRY_WAIT"
            attempt.status = "RETRY_WAIT"
            jitter = random.uniform(0.8, 1.2)
            run.available_at = now + timedelta(
                seconds=retry_delay_seconds(run.attempt_count) * jitter
            )
            run.error_category = "transient_workflow_error"
            run.sanitized_error = error
        else:
            run.status = "FAILED"
            attempt.status = "FAILED"
            run.finished_at = now
            run.error_category = "workflow_error"
            run.sanitized_error = error
        attempt.error_category = run.error_category
        attempt.sanitized_error = run.sanitized_error
        if result is not None:
            for step in result.get("steps", []):
                task_id = str(step["step"])
                task = session.scalar(
                    select(TaskRun)
                    .where(
                        TaskRun.workflow_run_id == run.id,
                        TaskRun.task_id == task_id,
                    )
                    .with_for_update()
                )
                if task is None:
                    task = TaskRun(
                        workflow_run_id=run.id,
                        task_id=task_id,
                        task_name=task_id,
                        status=str(step.get("status", "FAILED")),
                        attempt_count=run.attempt_count,
                        started_at=attempt.started_at,
                    )
                    session.add(task)
                task.status = str(step.get("status", "FAILED"))
                task.attempt_count = run.attempt_count
                task.finished_at = now
                task.error_category = step.get("error_category")
                task.sanitized_error = step.get("error_category")
                task.result_summary = {
                    "http_status": step.get("http_status"),
                    "duration_ms": step.get("duration_ms"),
                }
        session.add(
            ExecutionEvent(
                workflow_run_id=run.id,
                event_type=f"RUN_{run.status}",
                message=f"Workflow attempt {run.status.lower()}",
                details={
                    "duration_ms": elapsed_ms,
                    "attempt": run.attempt_count,
                    "result": result if succeeded else None,
                    "error_category": run.error_category,
                },
            )
        )
    return succeeded


def worker_once(engine: Engine, worker_id: str) -> bool:
    claim = claim_one(engine, worker_id)
    if claim is None:
        return False
    execute_claim(engine, worker_id, claim)
    return True


def try_worker_singleton_lock(connection: Any) -> bool:
    return bool(
        connection.execute(
            text("SELECT pg_try_advisory_lock(:lock_key)"), {"lock_key": WORKER_LOCK_KEY}
        ).scalar_one()
    )


def release_worker_singleton_lock(connection: Any) -> None:
    connection.execute(text("SELECT pg_advisory_unlock(:lock_key)"), {"lock_key": WORKER_LOCK_KEY})
    connection.commit()


def run_worker(engine: Engine, *, poll_seconds: float = 1, stop_event: Any) -> None:
    if not 0.25 <= poll_seconds <= 30:
        raise ValueError("worker poll interval must be between 0.25 and 30 seconds")
    worker_id = f"worker:{socket.gethostname()}:{uuid.uuid4().hex[:12]}"
    with engine.connect() as lock_connection:
        if not try_worker_singleton_lock(lock_connection):
            lock_connection.commit()
            raise RuntimeError("A project workflow worker already holds the singleton lock")
        lock_connection.commit()
        try:
            backoff = 0.5
            while not stop_event.is_set():
                try:
                    if worker_once(engine, worker_id):
                        backoff = 0.5
                    else:
                        stop_event.wait(poll_seconds)
                except Exception as exc:
                    LOGGER.warning(
                        "worker_database_unavailable", extra={"error_type": type(exc).__name__}
                    )
                    stop_event.wait(backoff)
                    backoff = min(backoff * 2, 30.0)
        finally:
            release_worker_singleton_lock(lock_connection)
