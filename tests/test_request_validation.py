from fastapi.testclient import TestClient

from backend.main import app
import backend.main as main_module


def test_search_rejects_empty_question_before_index_lookup():
    response = TestClient(app).get("/api/documents/12345678-1234-5678-1234-567812345678/search", params={"q": ""})

    assert response.status_code == 422


def test_search_rejects_limit_above_allowed_range():
    response = TestClient(app).get("/api/documents/12345678-1234-5678-1234-567812345678/search", params={"q": "revenue", "limit": 100})

    assert response.status_code == 422


def test_search_rejects_whitespace_only_question():
    response = TestClient(app).get("/api/documents/12345678-1234-5678-1234-567812345678/search", params={"q": "   "})

    assert response.status_code == 422


def test_search_trims_question_before_retrieval(monkeypatch):
    class FakeIndex:
        def search(self, query, limit):
            assert query == "revenue"
            return []

    monkeypatch.setattr(main_module, "get_index", lambda document_id: FakeIndex())
    response = TestClient(app).get(
        "/api/documents/12345678-1234-5678-1234-567812345678/search",
        params={"q": "  revenue  "},
    )

    assert response.status_code == 200
    assert response.json()["query"] == "revenue"
