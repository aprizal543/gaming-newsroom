from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.modules.automation.models import (
    ExecutionEvent,
    RuntimeHeartbeat,
    WorkflowAttempt,
    WorkflowDefinition,
    WorkflowRun,
    WorkflowSchedule,
)

router = APIRouter(tags=["automation"])


def _session(request: Request) -> Session:
    engine = getattr(request.app.state, "database_engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Database is unavailable")
    return Session(engine)


@router.get("/automation/status")
def automation_status(request: Request) -> dict[str, object]:
    now = datetime.now(UTC)
    try:
        with _session(request) as session:
            rows = session.scalars(select(RuntimeHeartbeat)).all()
            return {
                "database": "connected",
                "scheduler": [
                    {
                        "id": row.component_id,
                        "online": (now - row.last_seen_at).total_seconds() <= 20,
                        "last_seen_at": row.last_seen_at,
                        "last_success_at": row.last_success_at,
                    }
                    for row in rows
                    if row.component_type == "scheduler"
                ],
                "workers": [
                    {
                        "id": row.component_id,
                        "online": (now - row.last_seen_at).total_seconds() <= 15,
                        "last_seen_at": row.last_seen_at,
                        "last_success_at": row.last_success_at,
                        "active_run_id": row.active_run_id,
                    }
                    for row in rows
                    if row.component_type == "worker"
                ],
                "observed_at": now,
                "writes_enabled": False,
            }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Automation state is unavailable") from exc


@router.get("/workflows")
def workflows(request: Request) -> dict[str, object]:
    with _session(request) as session:
        items = session.scalars(
            select(WorkflowDefinition).order_by(WorkflowDefinition.workflow_id)
        ).all()
        return {
            "items": [
                {
                    "workflow_id": item.workflow_id,
                    "name": item.name,
                    "description": item.description,
                    "version": item.version,
                    "is_enabled": item.is_enabled,
                }
                for item in items
            ]
        }


@router.get("/workflows/{workflow_id}")
def workflow_detail(workflow_id: str, request: Request) -> dict[str, object]:
    with _session(request) as session:
        item = session.get(WorkflowDefinition, workflow_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Workflow not found")
        schedules = session.scalars(
            select(WorkflowSchedule).where(WorkflowSchedule.workflow_id == workflow_id)
        ).all()
        return {
            "workflow_id": item.workflow_id,
            "name": item.name,
            "description": item.description,
            "version": item.version,
            "is_enabled": item.is_enabled,
            "schedules": [
                {
                    "id": row.id,
                    "trigger_type": row.trigger_type,
                    "interval_seconds": row.interval_seconds,
                    "is_enabled": row.is_enabled,
                    "next_run_at": row.next_run_at,
                }
                for row in schedules
            ],
        }


@router.get("/workflow-runs")
def workflow_runs(
    request: Request,
    limit: int = Query(25, ge=1, le=100),
    status: str | None = Query(
        None, pattern="^(PENDING|RUNNING|RETRY_WAIT|SUCCEEDED|FAILED|CANCELLED)$"
    ),
    workflow_id: str | None = Query(None, max_length=64),
) -> dict[str, object]:
    with _session(request) as session:
        query = (
            select(WorkflowRun)
            .order_by(WorkflowRun.created_at.desc(), WorkflowRun.id.desc())
            .limit(limit)
        )
        if status:
            query = query.where(WorkflowRun.status == status)
        if workflow_id:
            query = query.where(WorkflowRun.workflow_id == workflow_id)
        rows = session.scalars(query).all()
        return {
            "items": [
                {
                    "id": row.id,
                    "workflow_id": row.workflow_id,
                    "status": row.status,
                    "trigger_type": row.trigger_type,
                    "attempt_count": row.attempt_count,
                    "max_attempts": row.max_attempts,
                    "created_at": row.created_at,
                    "started_at": row.started_at,
                    "finished_at": row.finished_at,
                    "scheduled_at": row.scheduled_at,
                    "sanitized_error": row.sanitized_error,
                }
                for row in rows
            ],
            "limit": limit,
        }


@router.get("/workflow-runs/{run_id}")
def workflow_run_detail(run_id: UUID, request: Request) -> dict[str, object]:
    with _session(request) as session:
        run = session.get(WorkflowRun, run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Workflow run not found")
        attempts = session.scalars(
            select(WorkflowAttempt)
            .where(WorkflowAttempt.workflow_run_id == run_id)
            .order_by(WorkflowAttempt.attempt_number)
        ).all()
        events = session.scalars(
            select(ExecutionEvent)
            .where(ExecutionEvent.workflow_run_id == run_id)
            .order_by(ExecutionEvent.created_at)
        ).all()
        return {
            "id": run.id,
            "workflow_id": run.workflow_id,
            "status": run.status,
            "attempt_count": run.attempt_count,
            "max_attempts": run.max_attempts,
            "correlation_id": run.correlation_id,
            "created_at": run.created_at,
            "started_at": run.started_at,
            "finished_at": run.finished_at,
            "error_category": run.error_category,
            "sanitized_error": run.sanitized_error,
            "attempts": [
                {
                    "attempt_number": row.attempt_number,
                    "status": row.status,
                    "started_at": row.started_at,
                    "finished_at": row.finished_at,
                    "error_category": row.error_category,
                    "sanitized_error": row.sanitized_error,
                }
                for row in attempts
            ],
            "events": [
                {
                    "event_type": row.event_type,
                    "message": row.message,
                    "details": row.details,
                    "created_at": row.created_at,
                }
                for row in events
            ],
        }


@router.get("/schedules")
def schedules(request: Request) -> dict[str, object]:
    with _session(request) as session:
        rows = session.scalars(select(WorkflowSchedule).order_by(WorkflowSchedule.created_at)).all()
        return {
            "items": [
                {
                    "id": row.id,
                    "workflow_id": row.workflow_id,
                    "trigger_type": row.trigger_type,
                    "interval_seconds": row.interval_seconds,
                    "is_enabled": row.is_enabled,
                    "next_run_at": row.next_run_at,
                    "timezone": row.timezone,
                }
                for row in rows
            ]
        }


@router.post("/workflows/{workflow_id}/runs", status_code=403)
def manual_run_disabled(workflow_id: str) -> None:
    del workflow_id
    raise HTTPException(status_code=403, detail="Automation mutations are disabled")


@router.post("/workflow-runs/{run_id}/cancel", status_code=403)
def cancellation_disabled(run_id: UUID) -> None:
    del run_id
    raise HTTPException(status_code=403, detail="Automation mutations are disabled")


@router.patch("/schedules/{schedule_id}", status_code=403)
def schedule_update_disabled(schedule_id: UUID) -> None:
    del schedule_id
    raise HTTPException(status_code=403, detail="Automation mutations are disabled")
