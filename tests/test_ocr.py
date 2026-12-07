from backend.ocr import extract_ocr_text


def test_ocr_fallback_returns_text_or_empty_string():
    class EmptyPage:
        number = 0

        def get_pixmap(self, **kwargs):
            raise RuntimeError("OCR engine not available in test")

    assert extract_ocr_text(EmptyPage()) == ""
