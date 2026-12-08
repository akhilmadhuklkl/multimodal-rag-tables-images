import pymupdf
from pathlib import Path
from fastapi.testclient import TestClient

from backend.main import app, indexes


def make_pdf() -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Revenue was 180 in 2024.")
    content = document.tobytes()
    document.close()
    return content


def test_document_flow_uploads_inspects_indexes_searches_and_answers(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = TestClient(app)

    upload = client.post(
        "/api/documents/upload",
        files={"file": ("e2e-report.pdf", make_pdf(), "application/pdf")},
    )
    assert upload.status_code == 200
    document_id = upload.json()["document_id"]
    stored_path = Path(upload.json()["path"])

    inspection = client.get(f"/api/documents/{document_id}/inspect")
    assert inspection.status_code == 200
    assert inspection.json()["page_count"] == 1

    indexed = client.post(f"/api/documents/{document_id}/index")
    assert indexed.status_code == 200
    assert indexed.json()["status"] == "indexed"

    search = client.get(f"/api/documents/{document_id}/search", params={"q": "2024 revenue"})
    assert search.status_code == 200
    assert search.json()["results"][0]["page_number"] == 1

    answer = client.post(f"/api/documents/{document_id}/ask", params={"q": "What was the revenue?"})
    assert answer.status_code == 200
    assert answer.json()["status"] == "retrieval_only"

    indexes.pop(document_id, None)
    workspace = client.get(f"/api/documents/{document_id}/workspace")
    assert workspace.status_code == 200
    assert workspace.json()["status"] == "ready"
    stored_path.unlink(missing_ok=True)
