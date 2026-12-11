import asyncio
import logging
import uuid
from dataclasses import dataclass
from typing import Literal

import httpx

logger = logging.getLogger(__name__)
API_BASE_URL = "http://127.0.0.1:8000"


@dataclass(frozen=True)
class HealthCheck:
    name: str
    status: Literal["PASS", "FAIL"]
    attempts: int
    http_status: int | None = None
    error_category: str | None = None
    message: str | None = None


@dataclass(frozen=True)
class HealthFlowResult:
    workflow_id: str
    run_id: str
    status: Literal["PASS", "FAIL"]
    checks: tuple[HealthCheck, ...]


async def _check_endpoint(
    client: httpx.AsyncClient,
    *,
    name: str,
    path: str,
    expected_status: str,
    timeout_seconds: float,
    max_attempts: int,
    retry_delay_seconds: float,
    correlation_id: str,
) -> HealthCheck:
    for attempt in range(1, max_attempts + 1):
        try:
            response = await client.get(
                f"{API_BASE_URL}{path}",
                timeout=timeout_seconds,
                headers={"X-Correlation-ID": correlation_id},
            )
        except httpx.TimeoutException:
            check = HealthCheck(
                name,
                "FAIL",
                attempt,
                error_category="timeout",
                message="Health endpoint timed out.",
            )
        except httpx.ConnectError:
            check = HealthCheck(
                name,
                "FAIL",
                attempt,
                error_category="connection",
                message="Backend connection failed.",
            )
        except httpx.TransportError:
            check = HealthCheck(
                name,
                "FAIL",
                attempt,
                error_category="transport",
                message="Backend transport failed.",
            )
        else:
            try:
                payload = response.json()
            except ValueError:
                payload = None

            if response.status_code == 503 and path.endswith("/ready"):
                check = HealthCheck(
                    name,
                    "FAIL",
                    attempt,
                    http_status=503,
                    error_category="not_ready",
                    message="Backend is live but a required dependency is unavailable.",
                )
            elif response.status_code in {500, 502, 503, 504}:
                check = HealthCheck(
                    name,
                    "FAIL",
                    attempt,
                    http_status=response.status_code,
                    error_category="http_transient",
                    message=f"Health endpoint returned HTTP {response.status_code}.",
                )
            elif response.status_code != 200:
                return HealthCheck(
                    name,
                    "FAIL",
                    attempt,
                    http_status=response.status_code,
                    error_category="http_status",
                    message=f"Health endpoint returned HTTP {response.status_code}.",
                )
            elif not isinstance(payload, dict) or payload.get("status") != expected_status:
                return HealthCheck(
                    name,
                    "FAIL",
                    attempt,
                    http_status=200,
                    error_category="schema",
                    message="Health endpoint returned an unexpected response schema.",
                )
            elif path.endswith("/ready") and (
                not isinstance(payload.get("dependencies"), dict)
                or payload["dependencies"].get("database") != "ready"
            ):
                return HealthCheck(
                    name,
                    "FAIL",
                    attempt,
                    http_status=200,
                    error_category="schema",
                    message="Readiness response omitted a ready database dependency.",
                )
            else:
                return HealthCheck(name, "PASS", attempt, http_status=200)

        logger.info(
            "workflow_task_attempt",
            extra={
                "workflow_id": "WF-00",
                "task_id": name,
                "attempt": attempt,
                "status": check.status,
                "error_category": check.error_category,
                "correlation_id": correlation_id,
            },
        )
        if attempt < max_attempts and check.error_category in {
            "connection",
            "timeout",
            "transport",
            "http_transient",
        }:
            await asyncio.sleep(retry_delay_seconds)
            continue
        return check

    raise RuntimeError("unreachable retry state")


async def run_system_health_flow(
    client: httpx.AsyncClient | None = None,
    *,
    timeout_seconds: float = 2.5,
    max_attempts: int = 3,
    retry_delay_seconds: float = 0.25,
) -> HealthFlowResult:
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least one")
    if retry_delay_seconds < 0:
        raise ValueError("retry_delay_seconds cannot be negative")

    correlation_id = str(uuid.uuid4())
    owns_client = client is None
    active_client = client or httpx.AsyncClient(trust_env=False)
    try:
        checks = (
            await _check_endpoint(
                active_client,
                name="liveness",
                path="/api/v1/health/live",
                expected_status="alive",
                timeout_seconds=timeout_seconds,
                max_attempts=max_attempts,
                retry_delay_seconds=retry_delay_seconds,
                correlation_id=correlation_id,
            ),
            await _check_endpoint(
                active_client,
                name="readiness",
                path="/api/v1/health/ready",
                expected_status="ready",
                timeout_seconds=timeout_seconds,
                max_attempts=max_attempts,
                retry_delay_seconds=retry_delay_seconds,
                correlation_id=correlation_id,
            ),
        )
    finally:
        if owns_client:
            await active_client.aclose()

    status: Literal["PASS", "FAIL"] = (
        "PASS" if all(check.status == "PASS" for check in checks) else "FAIL"
    )
    result = HealthFlowResult("WF-00", str(uuid.uuid4()), status, checks)
    logger.info(
        "workflow_run_finished",
        extra={
            "workflow_id": result.workflow_id,
            "run_id": result.run_id,
            "status": result.status,
            "correlation_id": correlation_id,
            "task_count": len(result.checks),
        },
    )
    return result
