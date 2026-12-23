import re

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from uuid6 import uuid7

from src.domain.services import HeroService
from src.web.deps.services import get_hero_service
from src.web.main import app


def test_api_router_included(auth_headers):
    with TestClient(app) as client:
        response = client.get("/api", headers=auth_headers("GET", {}))
        assert response.status_code != status.HTTP_404_NOT_FOUND, (
            "API router not included or incorrect prefix"
        )


def test_default_response_class(auth_headers):
    with TestClient(app) as client:
        response = client.get("/api", headers=auth_headers("GET", {}))
        assert response.headers["content-type"] == "application/json", (
            "Default response class does not serialize to JSON"
        )


@pytest.mark.asyncio(loop_scope="session")
async def test_excluded_paths(client, mocker):
    # Readiness depends on the database; stub it so signing-exemption is asserted deterministically.
    mocker.patch("src.web.api.routes.health._check_database")

    excluded_paths = [
        "/docs",
        "/redoc",
        "/metrics",
        "/health",
        "/health/live",
        "/health/ready",
    ]
    for path in excluded_paths:
        response = await client.get(path)
        assert response.status_code == status.HTTP_200_OK, (
            f"Excluded path {path} did not return expected status"
        )


@pytest.mark.asyncio(loop_scope="session")
async def test_health_live_unauthenticated(client):
    response = await client.get("/health/live")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio(loop_scope="session")
async def test_health_ready_ok(client, mocker):
    mocker.patch("src.web.api.routes.health._check_database")

    response = await client.get("/health/ready")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio(loop_scope="session")
async def test_health_ready_dependency_unavailable(client, mocker, assert_problem):
    mocker.patch(
        "src.web.api.routes.health._check_database",
        side_effect=Exception("database down"),
    )

    response = await client.get("/health/ready")
    assert_problem(
        response,
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "Service unavailable",
        "Dependency unavailable: database",
        "/health/ready",
    )


@pytest.mark.asyncio(loop_scope="session")
async def test_health_endpoint_unauthenticated(client):
    response = await client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio(loop_scope="session")
async def test_validation_error_is_a_problem(client, auth_headers, assert_problem):
    body = {"name": "No Age", "secret_name": "Secret", "age": "not-a-number"}
    response = await client.post("/api/heroes/", json=body, headers=auth_headers("POST", body))

    assert_problem(
        response,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "Validation failed",
        "One or more fields are invalid.",
        "/api/heroes/",
    )
    assert any(error["field"] == "age" for error in response.json()["errors"])


@pytest.mark.asyncio(loop_scope="session")
async def test_unexpected_error_is_a_problem(client, auth_headers, mocker, assert_problem):
    service_mock = mocker.MagicMock(HeroService)
    service_mock.get_hero.side_effect = RuntimeError("boom")

    def _override():
        return service_mock

    app.dependency_overrides[get_hero_service] = _override

    missing_uuid = uuid7()
    response = await client.get(f"/api/heroes/{missing_uuid}", headers=auth_headers("GET", {}))
    assert_problem(
        response,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Internal server error",
        "An unexpected error occurred.",
        f"/api/heroes/{missing_uuid}",
    )
    assert "boom" not in response.text

    app.dependency_overrides.clear()


def test_signature_middleware_http_exception():
    with TestClient(app) as client:
        response = client.get("/api/heroes/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.headers["content-type"] == "application/problem+json"

        body = response.json()

        assert body["title"] == "Unauthorized"
        assert body["detail"] == "Missing signature or timestamp"
        assert body["status"] == status.HTTP_401_UNAUTHORIZED
        assert body["instance"] == "/api/heroes/"
        assert re.fullmatch(r"[0-9a-f]{32}", body["trace_id"])


async def test_security_headers_present_on_response(client):
    response = await client.get("/health/live")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "Strict-Transport-Security" not in response.headers


async def test_hsts_header_present_over_https(client):
    response = await client.get("https://example.test/health/live")

    assert response.headers["Strict-Transport-Security"].startswith("max-age=")


async def test_security_headers_present_on_error_response(client):
    response = await client.get("/api/heroes/")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "no-referrer"
