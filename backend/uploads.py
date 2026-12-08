"""Validation and local storage helpers for uploaded PDF documents."""

from pathlib import Path
from uuid import uuid4
import hashlib


MAX_UPLOAD_BYTES = 25 * 1024 * 1024


def validate_pdf(filename: str, content: bytes) -> None:
    """Reject unsupported, empty, oversized, or non-PDF uploads."""

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")
    if not content:
        raise ValueError("The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError("The PDF must be 25 MB or smaller.")
    if not content.startswith(b"%PDF"):
        raise ValueError("The uploaded file does not appear to be a valid PDF.")


def save_pdf(upload_directory: str, filename: str, content: bytes) -> dict[str, str | int]:
    """Validate and save a PDF with a generated ID."""

    validate_pdf(filename, content)
    document_id = str(uuid4())
    destination = Path(upload_directory)
    destination.mkdir(parents=True, exist_ok=True)
    stored_path = destination / f"{document_id}.pdf"
    stored_path.write_bytes(content)
    return {
        "document_id": document_id,
        "filename": Path(filename).name,
        "size_bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
        "path": str(stored_path),
    }
