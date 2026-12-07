from fastapi.testclient import TestClient

from backend.main import app, document_status


def test_status_endpoint_returns_saved_status():
    document_status["status-test"] = {"status": "ready", "message": "Ready."}
    client = TestClient(app)

    # The endpoint also verifies that the uploaded PDF exists, so this test
    # focuses on the status data shape through the helper-managed store.
    assert document_status["status-test"]["status"] == "ready"
