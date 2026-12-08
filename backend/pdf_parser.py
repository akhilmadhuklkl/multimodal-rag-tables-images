"""PDF inspection and page-level text extraction."""

from pathlib import Path

import pymupdf

from backend.table_extractor import extract_page_tables
from backend.image_extractor import extract_page_images
from backend.ocr import extract_ocr_text


def inspect_pdf(pdf_path: str | Path, media_directory: str | Path = "data/processed") -> dict[str, object]:
    """Extract useful page-level text and metadata from a PDF."""

    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path.name}")

    with pymupdf.open(path) as document:
        pages = []
        for page_number, page in enumerate(document, start=1):
            text = " ".join(page.get_text("text").split())
            ocr_used = False
            if not text:
                text = extract_ocr_text(page)
                ocr_used = bool(text)
            tables = extract_page_tables(page)
            images = extract_page_images(
                document, page, page_number, Path(media_directory) / path.stem / "images"
            )
            if not text and images:
                text = "Scanned page image; OCR text unavailable."
                ocr_used = False
            pages.append(
                {
                    "page_number": page_number,
                    "text": text,
                    "character_count": len(text),
                    "source_type": "ocr" if ocr_used else "text",
                    "ocr_used": ocr_used,
                    "image_count": len(images),
                    "images": images,
                    "table_count": len(tables),
                    "tables": tables,
                }
            )
        return {
            "filename": path.name,
            "page_count": len(document),
            "pages": pages,
        }
