import pytest
from fastapi import status
from fastapi.testclient import TestClient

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
async def test_excluded_paths(client):
    excluded_paths = ["/docs", "/redoc", "/metrics", "/health"]
    for path in excluded_paths:
        response = await client.get(path)
        assert response.status_code == status.HTTP_200_OK, (
            f"Excluded path {path} did not return expected status"
        )


@pytest.mark.asyncio(loop_scope="session")
async def test_health_endpoint_unauthenticated(client):
    response = await client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


def test_signature_middleware_http_exception():
    with TestClient(app) as client:
        response = client.get("/api/heroes/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

        assert response.json() == {
            "detail": "Missing signature or timestamp",
        }
