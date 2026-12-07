import pytest

from backend.security import validate_document_id


def test_validate_document_id_accepts_uuid():
    value = "12345678-1234-5678-1234-567812345678"
    assert validate_document_id(value) == value


def test_validate_document_id_rejects_path_like_input():
    with pytest.raises(ValueError, match="Invalid document ID"):
        validate_document_id("..\\secret")
