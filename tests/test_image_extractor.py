import pymupdf

from backend.image_extractor import extract_page_images


def test_extract_page_images_returns_empty_for_text_only_page(tmp_path):
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Text only")

    assert extract_page_images(document, page, 1, tmp_path) == []

    document.close()
