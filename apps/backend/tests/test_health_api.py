import re

from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import create_app


def make_settings(**overrides: object) -> Settings:
    values: dict[str, object] = {
        "_env_file": None,
        "app_name": "AI Gaming Newsroom",
        "app_version": "0.1.0",
        "app_env": "test",
        "log_level": "WARNING",
    }
    values.update(overrides)
    return Settings(**values)


def test_live_health_is_independent_of_database() -> None:
    with TestClient(create_app(make_settings())) as client:
        response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "alive"}
    assert re.fullmatch(r"[A-Za-z0-9._-]{1,128}", response.headers["X-Request-ID"])


def test_development_dashboard_origin_can_read_health_endpoints() -> None:
    with TestClient(create_app(make_settings(app_env="development"))) as client:
        response = client.get(
            "/api/v1/health/live",
            headers={"Origin": "http://127.0.0.1:5173"},
        )

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == "http://127.0.0.1:5173"
    assert "Access-Control-Allow-Credentials" not in response.headers


def test_untrusted_dashboard_origin_is_not_allowed() -> None:
    with TestClient(create_app(make_settings(app_env="development"))) as client:
        response = client.get(
            "/api/v1/health/live",
            headers={"Origin": "https://example.com"},
        )

    assert response.status_code == 200
    assert "Access-Control-Allow-Origin" not in response.headers


def test_readiness_fails_when_database_is_not_configured() -> None:
    with TestClient(create_app(make_settings())) as client:
        response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
    assert response.json() == {
        "status": "not_ready",
        "dependencies": {"database": "not_configured"},
    }


def test_readiness_fails_without_exposing_unreachable_database_credentials() -> None:
    settings = make_settings(
        database_url=SecretStr(
            "postgresql+psycopg://private-user:private-password@127.0.0.1:1/gaming_newsroom_db"
        )
    )
    with TestClient(create_app(settings)) as client:
        response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
    assert response.json() == {
        "status": "not_ready",
        "dependencies": {"database": "unavailable"},
    }
    assert "private-password" not in response.text
    assert "private-user" not in response.text


def test_system_info_contains_only_allowlisted_fields() -> None:
    settings = make_settings(
        database_url=SecretStr(
            "postgresql+psycopg://private-user:private-password@127.0.0.1:5432/gaming_newsroom_db"
        )
    )
    with TestClient(create_app(settings)) as client:
        response = client.get("/api/v1/system/info")

    assert response.status_code == 200
    assert response.json() == {
        "name": "AI Gaming Newsroom",
        "version": "0.1.0",
        "environment": "test",
    }
    assert "private-password" not in response.text


def test_untrusted_request_id_is_replaced() -> None:
    with TestClient(create_app(make_settings())) as client:
        response = client.get(
            "/api/v1/health/live",
            headers={"X-Request-ID": "contains spaces"},
        )

    request_id = response.headers["X-Request-ID"]
    assert request_id != "contains spaces"
    assert re.fullmatch(r"[A-Za-z0-9._-]{1,128}", request_id)


def test_valid_request_id_is_preserved() -> None:
    with TestClient(create_app(make_settings())) as client:
        response = client.get(
            "/api/v1/health/live",
            headers={"X-Request-ID": "newsroom.test_01"},
        )

    assert response.headers["X-Request-ID"] == "newsroom.test_01"


def test_not_found_uses_safe_error_envelope() -> None:
    with TestClient(create_app(make_settings())) as client:
        response = client.get("/api/v1/not-a-route")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": "Not Found",
            "request_id": response.headers["X-Request-ID"],
        }
    }


def test_automation_mutations_require_configured_bearer_authentication() -> None:
    with TestClient(create_app(make_settings())) as client:
        responses = [
            client.post("/api/v1/workflows/WF-00/runs", headers={"Idempotency-Key": "test"}),
            client.post("/api/v1/workflow-runs/00000000-0000-0000-0000-000000000001/cancel"),
            client.patch(
                "/api/v1/schedules/00000000-0000-0000-0000-000000000001", json={"is_enabled": True}
            ),
        ]

    assert [response.status_code for response in responses] == [503, 503, 503]
    assert all(
        response.json()["error"]["message"] == "Mutation authentication is not configured"
        for response in responses
    )


def test_mutation_auth_rejects_bad_token_and_accepts_configured_token() -> None:
    token = "unit-test-only-secret-token-with-32chars"
    with TestClient(create_app(make_settings(automation_api_token=SecretStr(token)))) as client:
        missing = client.post("/api/v1/workflows/WF-00/runs", headers={"Idempotency-Key": "x"})
        invalid = client.post(
            "/api/v1/workflows/WF-00/runs",
            headers={"Authorization": "Bearer wrong", "Idempotency-Key": "x"},
        )
        accepted = client.post(
            "/api/v1/workflows/WF-00/runs",
            headers={"Authorization": f"Bearer {token}", "Idempotency-Key": "x"},
        )

    assert missing.status_code == invalid.status_code == 401
    assert accepted.status_code != 401
    assert token not in missing.text + invalid.text + accepted.text


def test_mutation_auth_rejects_weak_configured_token() -> None:
    with TestClient(
        create_app(make_settings(automation_api_token=SecretStr("too-short")))
    ) as client:
        response = client.post(
            "/api/v1/workflows/WF-00/runs",
            headers={"Authorization": "Bearer too-short", "Idempotency-Key": "x"},
        )

    assert response.status_code == 503
    assert "too-short" not in response.text
