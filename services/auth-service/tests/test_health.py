"""Tests for GET /health."""

from fastapi.testclient import TestClient

from app.main import app

# A fake HTTP client that calls the app directly, without starting a real server.
client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {"status": "ok"}


def test_unknown_returns_404() -> None:
    response = client.get("/healths")

    assert response.status_code == 404
