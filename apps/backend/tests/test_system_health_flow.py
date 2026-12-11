import httpx
import pytest

from app.modules.automation.system_health import run_system_health_flow


@pytest.mark.anyio
async def test_health_flow_reports_liveness_and_readiness_results() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/live"):
            return httpx.Response(200, json={"status": "alive"})
        return httpx.Response(
            503,
            json={"status": "not_ready", "dependencies": {"database": "unavailable"}},
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await run_system_health_flow(client, retry_delay_seconds=0)

    assert result.status == "FAIL"
    assert result.checks[0].status == "PASS"
    assert result.checks[1].status == "FAIL"
    assert result.checks[1].http_status == 503
    assert result.checks[1].attempts == 1


@pytest.mark.anyio
async def test_health_flow_retries_connection_failures_with_bounded_attempts() -> None:
    calls = 0

    async def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ConnectError("offline")

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await run_system_health_flow(
            client,
            max_attempts=2,
            retry_delay_seconds=0,
        )

    assert calls == 4
    assert result.status == "FAIL"
    assert result.checks[0].attempts == 2
    assert result.checks[1].attempts == 2
    assert result.checks[0].error_category == "connection"


@pytest.mark.anyio
async def test_health_flow_retries_timeouts_with_bounded_attempts() -> None:
    calls = 0

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ReadTimeout("slow response", request=request)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await run_system_health_flow(
            client,
            max_attempts=2,
            retry_delay_seconds=0,
        )

    assert calls == 4
    assert result.status == "FAIL"
    assert [check.attempts for check in result.checks] == [2, 2]
    assert {check.error_category for check in result.checks} == {"timeout"}


@pytest.mark.anyio
async def test_health_flow_rejects_invalid_success_payload() -> None:
    async def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"status": "success"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await run_system_health_flow(client, max_attempts=1)

    assert result.status == "FAIL"
    assert result.checks[0].error_category == "schema"
