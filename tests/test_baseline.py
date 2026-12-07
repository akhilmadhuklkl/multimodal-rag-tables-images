from backend.baseline import text_only_records


def test_text_only_baseline_excludes_tables_and_images():
    records = [
        {"content_type": "text", "content": "paragraph"},
        {"content_type": "ocr", "content": "scanned text"},
        {"content_type": "table", "content": "table"},
        {"content_type": "image", "content": "chart description"},
    ]

    result = text_only_records(records)

    assert [record["content_type"] for record in result] == ["text", "ocr"]
