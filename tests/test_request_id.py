from fastapi.testclient import TestClient

from backend.main import app


def test_health_returns_request_id_header():
    response = TestClient(app).get("/api/health", headers={"X-Request-ID": "test-request-123"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-request-123"
