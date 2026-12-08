from fastapi.testclient import TestClient

from backend.main import app


def test_health_returns_request_id_header_and_logs_completion(caplog):
    response = TestClient(app).get("/api/health", headers={"X-Request-ID": "test-request-123"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-request-123"
    completion = next(record for record in caplog.records if record.message == "request_completed")
    assert completion.event_data == {
        "request_id": "test-request-123",
        "method": "GET",
        "path": "/api/health",
        "status_code": 200,
    }
