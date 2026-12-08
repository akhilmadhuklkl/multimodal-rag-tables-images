import pytest

from backend.uploads import save_pdf, validate_pdf


def test_validate_pdf_accepts_pdf_signature():
    validate_pdf("report.pdf", b"%PDF-1.7 sample")


def test_validate_pdf_rejects_non_pdf_content():
    with pytest.raises(ValueError, match="valid PDF"):
        validate_pdf("report.pdf", b"not a pdf")


def test_save_pdf_returns_document_metadata(tmp_path):
    result = save_pdf(str(tmp_path), "annual report.pdf", b"%PDF-1.7 sample")

    assert result["filename"] == "annual report.pdf"
    assert result["size_bytes"] == len(b"%PDF-1.7 sample")
    assert len(result["sha256"]) == 64
    assert (tmp_path / f"{result['document_id']}.pdf").exists()
