from backend.ocr import extract_ocr_text


def test_ocr_fallback_returns_text_or_empty_string():
    class EmptyPage:
        number = 0

        def get_pixmap(self, **kwargs):
            raise RuntimeError("OCR engine not available in test")

    assert extract_ocr_text(EmptyPage()) == ""


def test_ocr_uses_upscaled_grayscale_page(monkeypatch):
    calls = {}

    class FakePixmap:
        width = 2
        height = 2
        samples = b"\x00" * 12

    class FakePage:
        def get_pixmap(self, **kwargs):
            calls.update(kwargs)
            return FakePixmap()

    class FakeTesseract:
        @staticmethod
        def image_to_string(image):
            assert image.mode == "L"
            return " Scanned text "

    monkeypatch.setitem(__import__("sys").modules, "pytesseract", FakeTesseract)

    assert extract_ocr_text(FakePage()) == "Scanned text"
    assert calls["matrix"].a == 2
