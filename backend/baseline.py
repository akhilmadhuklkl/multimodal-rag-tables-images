"""Text-only RAG baseline construction."""


def text_only_records(records: list[dict[str, object]]) -> list[dict[str, object]]:
    """Keep only paragraph text and OCR text for the baseline."""

    return [record for record in records if record.get("content_type") in {"text", "ocr"}]
