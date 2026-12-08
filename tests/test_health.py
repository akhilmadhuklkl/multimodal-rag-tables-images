from fastapi.testclient import TestClient

from backend.main import app


def test_health_reports_loaded_index_count():
    response = TestClient(app).get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert isinstance(response.json()["loaded_indexes"], int)
