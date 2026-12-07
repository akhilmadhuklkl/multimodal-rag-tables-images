"""Input validation helpers for document identifiers."""

from uuid import UUID


def validate_document_id(document_id: str) -> str:
    """Accept only UUID document IDs created by the upload flow."""
    try:
        return str(UUID(document_id))
    except ValueError as error:
        raise ValueError("Invalid document ID.") from error
