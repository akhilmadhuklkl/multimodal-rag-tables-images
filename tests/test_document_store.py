from backend.document_store import load_documents, rename_document, save_document, set_favorite, set_tags


def test_document_store_saves_and_replaces_metadata(tmp_path):
    path = tmp_path / "documents.json"
    save_document(path, {"document_id": "1", "filename": "one.pdf", "status": "uploaded"})
    save_document(path, {"document_id": "1", "filename": "one.pdf", "status": "ready"})

    documents = load_documents(path)

    assert len(documents) == 1
    assert documents[0]["status"] == "ready"


def test_rename_document_updates_display_name(tmp_path):
    path = tmp_path / "documents.json"
    save_document(path, {"document_id": "1", "filename": "one.pdf"})

    assert rename_document(path, "1", "Annual Report") is True
    assert load_documents(path)[0]["display_name"] == "Annual Report"


def test_set_favorite_updates_marker(tmp_path):
    path = tmp_path / "documents.json"
    save_document(path, {"document_id": "1", "filename": "one.pdf"})

    assert set_favorite(path, "1", True) is True
    assert load_documents(path)[0]["favorite"] is True


def test_set_tags_updates_tag_list(tmp_path):
    path = tmp_path / "documents.json"
    save_document(path, {"document_id": "1", "filename": "one.pdf"})

    assert set_tags(path, "1", ["finance", "research"]) is True
    assert load_documents(path)[0]["tags"] == ["finance", "research"]
