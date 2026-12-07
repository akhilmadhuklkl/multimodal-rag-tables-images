import pymupdf

from backend.pdf_parser import inspect_pdf


def test_inspect_pdf_extracts_page_text_and_metadata(tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Revenue increased in 2024.")
    document.save(pdf_path)
    document.close()

    result = inspect_pdf(pdf_path)

    assert result["page_count"] == 1
    assert result["filename"] == "sample.pdf"
    assert result["pages"][0]["page_number"] == 1
    assert "Revenue increased in 2024." in result["pages"][0]["text"]
