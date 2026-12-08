"""Optional OCR support for scanned PDF pages."""

import pymupdf


def extract_ocr_text(page) -> str:
    """Run OCR on a page when Pillow and Tesseract are available.

    OCR is intentionally optional so normal text-based PDFs do not require a
    system OCR installation. An unavailable OCR engine returns an empty string.
    """

    try:
        import pytesseract
        from PIL import Image, ImageOps

        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
        image = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)
        image = ImageOps.autocontrast(ImageOps.grayscale(image))
        return " ".join(pytesseract.image_to_string(image).split())
    except Exception:
        return ""
