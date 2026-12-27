from collections.abc import Callable

from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.main import app, create_app


class ValidationPayload(BaseModel):
    count: int


def client_with_route(
    path: str, endpoint: Callable[..., object], methods: list[str]
) -> TestClient:
    test_app = create_app()
    test_app.add_api_route(path, endpoint, methods=methods, response_model=None)
    return TestClient(test_app, raise_server_exceptions=False)


def assert_common_error(response, status_code: int, code: str) -> dict:
    assert response.status_code == status_code
    payload = response.json()
    assert set(payload) == {"error", "meta"}
    assert set(payload["error"]) == {"code", "message", "details"}
    assert payload["error"]["code"] == code
    assert isinstance(payload["error"]["message"], str)
    assert isinstance(payload["error"]["details"], list)
    assert payload["meta"] == {}
    return payload


def test_health_check_returns_unchanged_success_envelope() -> None:
    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"data": {"status": "ok"}, "meta": {}}


def test_unknown_api_path_returns_common_404_error() -> None:
    response = TestClient(app).get("/api/v1/unknown")

    payload = assert_common_error(response, 404, "RESOURCE_NOT_FOUND")
    assert payload["error"]["details"] == []


def test_request_validation_returns_safe_422_details() -> None:
    def validation_endpoint(payload: ValidationPayload) -> dict[str, int]:
        return {"count": payload.count}

    client = client_with_route("/api/v1/test-validation", validation_endpoint, ["POST"])
    response = client.post("/api/v1/test-validation", json={"count": "not-a-number"})

    payload = assert_common_error(response, 422, "VALIDATION_ERROR")
    assert payload["error"]["details"] == [
        {"field": "body.count", "reason": "invalid value"}
    ]
    assert "not-a-number" not in response.text


def test_http_exception_preserves_status_without_exposing_detail() -> None:
    def conflict_endpoint() -> None:
        raise HTTPException(
            status_code=409,
            detail="C:\\internal\\source.py token=private-value",
        )

    client = client_with_route("/api/v1/test-conflict", conflict_endpoint, ["GET"])
    response = client.get("/api/v1/test-conflict")

    payload = assert_common_error(response, 409, "RESOURCE_CONFLICT")
    assert payload["error"]["details"] == []
    assert "internal" not in response.text
    assert "private-value" not in response.text


def test_unexpected_exception_returns_sanitized_500() -> None:
    def failing_endpoint() -> None:
        raise RuntimeError("C:\\private\\module.py api_key=secret-value")

    client = client_with_route("/api/v1/test-failure", failing_endpoint, ["GET"])
    response = client.get("/api/v1/test-failure")

    payload = assert_common_error(response, 500, "INTERNAL_SERVER_ERROR")
    assert payload["error"]["details"] == []
    assert "private" not in response.text
    assert "secret-value" not in response.text
    assert "Traceback" not in response.text


def test_cors_allows_only_configured_frontend_origin() -> None:
    client = TestClient(app)
    allowed = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3001",
            "Access-Control-Request-Method": "GET",
        },
    )
    disallowed = client.get(
        "/api/v1/health", headers={"Origin": "https://untrusted.example"}
    )

    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:3001"
    assert "access-control-allow-origin" not in disallowed.headers
