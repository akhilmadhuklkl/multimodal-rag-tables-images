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


def rename_document(path: str | Path, document_id: str, display_name: str) -> bool:
    """Update a document's display name without changing its stored files."""

    documents = load_documents(path)
    for document in documents:
        if document["document_id"] == document_id:
            document["display_name"] = display_name
            save_document(path, document)
            return True
    return False


def set_favorite(path: str | Path, document_id: str, favorite: bool) -> bool:
    """Set a document's favorite marker in the local registry."""

    documents = load_documents(path)
    for document in documents:
        if document["document_id"] == document_id:
            document["favorite"] = favorite
            save_document(path, document)
            return True
    return False


def set_tags(path: str | Path, document_id: str, tags: list[str]) -> bool:
    """Replace a document's normalized tag list."""

    documents = load_documents(path)
    for document in documents:
        if document["document_id"] == document_id:
            document["tags"] = tags
            save_document(path, document)
            return True
    return False


def delete_document(path: str | Path, document_id: str) -> dict[str, object] | None:
    """Remove one document from the registry and return its metadata."""
    documents = load_documents(path)
    remaining = []
    deleted = None
    for document in documents:
        if document["document_id"] == document_id:
            deleted = document
        else:
            remaining.append(document)
    if deleted is None:
        return None
    Path(path).write_text(json.dumps(remaining, indent=2), encoding="utf-8")
    return deleted
