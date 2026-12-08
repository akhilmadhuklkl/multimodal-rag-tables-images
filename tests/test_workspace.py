from fastapi.testclient import TestClient

from backend.main import app


def test_workspace_returns_conflict_when_saved_index_is_missing():
    response = TestClient(app).get("/api/documents/12345678-1234-5678-1234-567812345678/workspace")

    assert response.status_code == 409
    assert response.json()["detail"] == "No saved index exists for this document."
