"""PDF inspection and page-level text extraction."""

from pathlib import Path

import pymupdf


def inspect_pdf(pdf_path: str | Path) -> dict[str, object]:
    """Extract useful page-level text and metadata from a PDF."""

    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path.name}")

    with pymupdf.open(path) as document:
        pages = []
        for page_number, page in enumerate(document, start=1):
            text = " ".join(page.get_text("text").split())
            pages.append(
                {
                    "page_number": page_number,
                    "text": text,
                    "character_count": len(text),
                    "image_count": len(page.get_images(full=True)),
                }
            )
        return {
            "filename": path.name,
            "page_count": len(document),
            "pages": pages,
        }
