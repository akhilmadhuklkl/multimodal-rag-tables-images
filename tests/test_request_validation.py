from fastapi.testclient import TestClient

from backend.main import app


def test_search_rejects_empty_question_before_index_lookup():
    response = TestClient(app).get("/api/documents/12345678-1234-5678-1234-567812345678/search", params={"q": ""})

    assert response.status_code == 422


def test_search_rejects_limit_above_allowed_range():
    response = TestClient(app).get("/api/documents/12345678-1234-5678-1234-567812345678/search", params={"q": "revenue", "limit": 100})

    assert response.status_code == 422


def test_search_rejects_whitespace_only_question():
    response = TestClient(app).get("/api/documents/12345678-1234-5678-1234-567812345678/search", params={"q": "   "})

    assert response.status_code == 422
