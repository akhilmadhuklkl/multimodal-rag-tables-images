"""Extract embedded PDF images for later vision processing and UI previews."""

from pathlib import Path


def extract_page_images(document, page, page_number: int, output_directory: str | Path) -> list[dict[str, object]]:
    """Save unique embedded images from a page and return their metadata."""

    destination = Path(output_directory)
    images = []
    seen_xrefs = set()
    for image_number, image_info in enumerate(page.get_images(full=True), start=1):
        xref = image_info[0]
        if xref in seen_xrefs:
            continue
        seen_xrefs.add(xref)
        extracted = document.extract_image(xref)
        extension = extracted.get("ext", "bin")
        filename = f"page-{page_number}-image-{image_number}.{extension}"
        destination.mkdir(parents=True, exist_ok=True)
        (destination / filename).write_bytes(extracted["image"])
        images.append(
            {
                "image_number": image_number,
                "filename": filename,
                "width": extracted.get("width", 0),
                "height": extracted.get("height", 0),
                "extension": extension,
            }
        )
    return images
