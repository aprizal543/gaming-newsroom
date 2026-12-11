import hmac
import logging
from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query, Request
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.modules.automation.engine import MAX_ATTEMPTS
from app.modules.automation.models import (
    ExecutionEvent,
    RuntimeHeartbeat,
    WorkflowAttempt,
    WorkflowDefinition,
    WorkflowRun,
    WorkflowSchedule,
)

router = APIRouter(tags=["automation"])
LOGGER = logging.getLogger("gaming_newsroom.automation.api")


def _mutation_token(request: Request) -> str | None:
    configured = request.app.state.settings.automation_api_token
    if configured is None:
        return None
    token = configured.get_secret_value()
    return token if len(token) >= 32 else None


def _session(request: Request) -> Session:
    engine = getattr(request.app.state, "database_engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Database is unavailable")
    return Session(engine)


def _require_mutation_auth(request: Request, authorization: str | None) -> None:
    expected = _mutation_token(request)
    if expected is None:
        raise HTTPException(status_code=503, detail="Mutation authentication is not configured")
    supplied = authorization.removeprefix("Bearer ") if authorization else ""
    if (
        not authorization
        or not authorization.startswith("Bearer ")
        or not hmac.compare_digest(supplied, expected)
    ):
        raise HTTPException(status_code=401, detail="Mutation authentication required")


class ScheduleUpdate(BaseModel):
    is_enabled: bool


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
                "writes_enabled": _mutation_token(request) is not None,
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


@router.post("/workflows/{workflow_id}/runs", status_code=201)
def manual_run(
    workflow_id: str,
    request: Request,
    authorization: str | None = Header(default=None),
    idempotency_key: str = Header(min_length=1, max_length=160, alias="Idempotency-Key"),
) -> dict[str, object]:
    _require_mutation_auth(request, authorization)
    with _session(request) as session, session.begin():
        definition = session.get(WorkflowDefinition, workflow_id)
        if definition is None or not definition.is_enabled:
            raise HTTPException(status_code=404, detail="Enabled workflow not found")
        inserted_id = session.execute(
            insert(WorkflowRun)
            .values(
                workflow_id=workflow_id,
                status="PENDING",
                trigger_type="manual",
                idempotency_key=idempotency_key,
                max_attempts=MAX_ATTEMPTS,
                correlation_id=request.headers.get("X-Request-ID", "unknown"),
            )
            .on_conflict_do_nothing(constraint="uq_workflow_runs_idempotency")
            .returning(WorkflowRun.id)
        ).scalar_one_or_none()
        run = (
            session.get(WorkflowRun, inserted_id)
            if inserted_id
            else session.scalar(
                select(WorkflowRun).where(
                    WorkflowRun.workflow_id == workflow_id,
                    WorkflowRun.idempotency_key == idempotency_key,
                )
            )
        )
        assert run is not None
        if inserted_id is None:
            return {"id": run.id, "status": run.status, "idempotent_replay": True}
        session.add(
            ExecutionEvent(
                workflow_run_id=run.id,
                event_type="MANUAL_RUN_QUEUED",
                message="Manual workflow run queued",
                details={"trigger": "manual"},
            )
        )
        return {"id": run.id, "status": run.status, "idempotent_replay": False}


@router.post("/workflow-runs/{run_id}/cancel")
def cancel_run(
    run_id: UUID, request: Request, authorization: str | None = Header(default=None)
) -> dict[str, object]:
    _require_mutation_auth(request, authorization)
    with _session(request) as session, session.begin():
        run = session.scalar(select(WorkflowRun).where(WorkflowRun.id == run_id).with_for_update())
        if run is None:
            raise HTTPException(status_code=404, detail="Workflow run not found")
        if run.status in {"SUCCEEDED", "FAILED", "CANCELLED"}:
            if run.status != "CANCELLED":
                raise HTTPException(status_code=409, detail="Workflow run is already terminal")
        elif run.status == "RUNNING":
            run.cancel_requested = True
        elif run.status in {"PENDING", "RETRY_WAIT"}:
            run.status = "CANCELLED"
            run.finished_at = session.scalar(select(func.now()))
        else:
            raise HTTPException(status_code=409, detail="Workflow run cannot be cancelled")
        session.add(
            ExecutionEvent(
                workflow_run_id=run.id,
                event_type="CANCEL_REQUESTED",
                message="Workflow cancellation requested",
                details={"running": run.status == "RUNNING"},
            )
        )
        return {"id": run.id, "status": run.status, "cancel_requested": run.cancel_requested}


@router.patch("/schedules/{schedule_id}")
def update_schedule(
    schedule_id: UUID,
    payload: ScheduleUpdate,
    request: Request,
    authorization: str | None = Header(default=None),
) -> dict[str, object]:
    _require_mutation_auth(request, authorization)
    with _session(request) as session, session.begin():
        schedule = session.get(WorkflowSchedule, schedule_id, with_for_update=True)
        if schedule is None:
            raise HTTPException(status_code=404, detail="Schedule not found")
        schedule.is_enabled = payload.is_enabled
        schedule_id_value = schedule.id
        enabled = schedule.is_enabled
    LOGGER.info(
        "workflow_schedule_updated",
        extra={
            "schedule_id": str(schedule_id_value),
            "is_enabled": enabled,
            "request_id": getattr(request.state, "request_id", "unknown"),
        },
    )
    return {"id": schedule_id_value, "is_enabled": enabled}
