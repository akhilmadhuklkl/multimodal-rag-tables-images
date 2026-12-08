import pytest

from backend.security import validate_document_id
from fastapi.testclient import TestClient
from backend.main import app


def test_validate_document_id_accepts_uuid():
    value = "12345678-1234-5678-1234-567812345678"
    assert validate_document_id(value) == value


def test_validate_document_id_rejects_path_like_input():
    with pytest.raises(ValueError, match="Invalid document ID"):
        validate_document_id("..\\secret")


def test_invalid_document_id_returns_client_error():
    response = TestClient(app).get("/api/documents/not-a-uuid/status")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid document ID."


def test_workspace_rejects_invalid_document_id():
    response = TestClient(app).get("/api/documents/..%5Csecret/workspace")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid document ID."
