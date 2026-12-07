"""Small local JSON registry for uploaded document metadata."""

import json
from pathlib import Path


def load_documents(path: str | Path) -> list[dict[str, object]]:
    file_path = Path(path)
    if not file_path.exists():
        return []
    return json.loads(file_path.read_text(encoding="utf-8"))


def save_document(path: str | Path, document: dict[str, object]) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    documents = [item for item in load_documents(file_path) if item["document_id"] != document["document_id"]]
    documents.insert(0, document)
    file_path.write_text(json.dumps(documents, indent=2), encoding="utf-8")


def archive_document(path: str | Path, document_id: str) -> bool:
    """Mark a document archived without deleting its files."""
    documents = load_documents(path)
    for document in documents:
        if document["document_id"] == document_id:
            document["archived"] = True
            save_document(path, document)
            return True
    return False


def restore_document(path: str | Path, document_id: str) -> bool:
    """Remove the archived marker without changing document files."""
    documents = load_documents(path)
    for document in documents:
        if document["document_id"] == document_id:
            document["archived"] = False
            save_document(path, document)
            return True
    return False
