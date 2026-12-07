from backend.document_store import delete_document, load_documents, save_document


def test_delete_document_removes_registry_entry(tmp_path):
    path = tmp_path / "documents.json"
    save_document(path, {"document_id": "1", "filename": "one.pdf", "archived": True})

    assert delete_document(path, "1")["document_id"] == "1"
    assert load_documents(path) == []
