"""Fixtures shared by the HTTP-layer tests."""

import json
import re
from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient

from src.core.settings import settings
from src.web.api.signing import generate_signature
from src.web.deps import get_db_session
from src.web.main import app


@pytest.fixture
def assert_problem():
    def _assert_problem(response, status_code: int, title: str, detail: str, instance: str):
        assert response.status_code == status_code
        assert response.headers["content-type"] == "application/problem+json"

        body = response.json()

        assert body["type"] == "about:blank"
        assert body["title"] == title
        assert body["status"] == status_code
        assert body["detail"] == detail
        assert body["instance"] == instance
        assert re.fullmatch(r"[0-9a-f]{32}", body["trace_id"])

    return _assert_problem


# Setup fixtures


@pytest.fixture
async def client():
    # FastAPI 1.x runs 5xx handlers in the outermost ServerErrorMiddleware, which always
    # re-raises after sending the response (the server logs it). Production clients still
    # receive the problem body, so tests must do the same instead of seeing the raise.
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
        await client.aclose()


@pytest.fixture(autouse=True)
async def override_db_session(db_session):
    async def _override():
        yield db_session

    app.dependency_overrides[get_db_session] = _override
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers():
    def _auth_headers(method: str, body: dict):
        timestamp = str(datetime.now(UTC).timestamp() * 1000)
        str_body = json.dumps(body, separators=(",", ":")) if body else ""
        signature = generate_signature(method, str_body, timestamp, settings.secret_key)

        return {
            "x-signature": signature,
            "x-timestamp": timestamp,
            "Content-Type": "application/json",
        }

    return _auth_headers
