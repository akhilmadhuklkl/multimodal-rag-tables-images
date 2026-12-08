"""Convert inspection output into a consistent searchable record format."""


def table_to_markdown(rows: list[list[str]]) -> str:
    """Represent a table as readable Markdown while keeping its grid intact."""

    if not rows:
        return ""
    width = max(len(row) for row in rows)
    padded = [row + [""] * (width - len(row)) for row in rows]
    header = "| " + " | ".join(padded[0]) + " |"
    separator = "| " + " | ".join("---" for _ in range(width)) + " |"
    body = ["| " + " | ".join(row) + " |" for row in padded[1:]]
    return "\n".join([header, separator, *body])


def build_records(inspection: dict[str, object]) -> list[dict[str, object]]:
    """Create text, table, and image records with page-level provenance."""

    records = []
    for page in inspection["pages"]:
        page_number = page["page_number"]
        text = page["text"]
        if text:
            records.append(
                {
                    "record_id": f"page-{page_number}-text",
                    "content_type": page["source_type"],
                    "content": text,
                    "page_number": page_number,
                    "source_file": inspection["filename"],
                }
            )
        for table in page["tables"]:
            records.append(
                {
                    "record_id": f"page-{page_number}-table-{table['table_number']}",
                    "content_type": "table",
                    "content": table_to_markdown(table["rows"]),
                    "page_number": page_number,
                    "source_file": inspection["filename"],
                    "row_count": table["row_count"],
                    "column_count": table["column_count"],
                }
            )
        for image in page["images"]:
            description = image.get("description", "")
            page_text = page.get("text", "")
            image_content_type = "chart" if "chart" in f"{description} {page_text} {image.get('filename', '')}".lower() else "image"
            evidence_parts = []
            if description:
                evidence_parts.append(f"Vision description: {description}")
            if page_text:
                evidence_parts.append(f"Page text: {page_text}")
            fallback_content = "\n".join(evidence_parts) or f"image figure on page {page_number}"
            if page.get("image_count") and not description and not page_text and page.get("ocr_used") is False:
                fallback_content = f"scanned page image on page {page_number}; OCR text unavailable"
            records.append(
                {
                    "record_id": f"page-{page_number}-image-{image['image_number']}",
                    "content_type": image_content_type,
                    "content": fallback_content,
                    "page_number": page_number,
                    "source_file": inspection["filename"],
                    "filename": image["filename"],
                    "width": image["width"],
                    "height": image["height"],
                }
            )
    return records
