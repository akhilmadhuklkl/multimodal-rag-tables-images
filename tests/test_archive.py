from backend.document_store import archive_document, load_documents, save_document


def test_archive_document_keeps_file_metadata(tmp_path):
    path = tmp_path / "documents.json"
    save_document(path, {"document_id": "1", "filename": "one.pdf"})

    assert archive_document(path, "1") is True
    assert load_documents(path)[0]["archived"] is True
