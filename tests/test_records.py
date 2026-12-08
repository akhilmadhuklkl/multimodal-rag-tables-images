from backend.records import build_records, table_to_markdown


def test_table_to_markdown_keeps_headers_and_rows():
    assert table_to_markdown([["Year", "Revenue"], ["2024", "200"]]) == (
        "| Year | Revenue |\n| --- | --- |\n| 2024 | 200 |"
    )


def test_build_records_adds_provenance_and_content_types():
    inspection = {
        "filename": "report.pdf",
        "pages": [
            {
                "page_number": 2,
                "source_type": "text",
                "text": "Revenue grew.",
                "tables": [],
                "images": [],
            }
        ],
    }

    records = build_records(inspection)

    assert records == [{
        "record_id": "page-2-text",
        "content_type": "text",
        "content": "Revenue grew.",
        "page_number": 2,
        "source_file": "report.pdf",
    }]


def test_image_record_uses_page_text_when_description_is_missing():
    inspection = {
        "filename": "report.pdf",
        "pages": [{
            "page_number": 3,
            "source_type": "text",
            "text": "Revenue chart increased.",
            "tables": [],
            "images": [{"image_number": 1, "filename": "chart.png", "width": 10, "height": 10}],
        }],
    }

    records = build_records(inspection)

    assert records[1]["content"] == "Page text: Revenue chart increased."


def test_scanned_image_record_remains_searchable_without_ocr():
    inspection = {
        "filename": "scan.pdf",
        "pages": [{
            "page_number": 4,
            "source_type": "text",
            "text": "",
            "ocr_used": False,
            "image_count": 1,
            "tables": [],
            "images": [{"image_number": 1, "filename": "scan.png", "width": 10, "height": 10}],
        }],
    }

    records = build_records(inspection)

    assert "scanned page" in records[0]["content"]


def test_image_record_combines_vision_description_and_page_text():
    inspection = {
        "filename": "report.pdf",
        "pages": [{
            "page_number": 3,
            "source_type": "text",
            "text": "Revenue Growth",
            "ocr_used": False,
            "image_count": 1,
            "tables": [],
            "images": [{"image_number": 1, "filename": "chart.png", "width": 10, "height": 10, "description": "Bars increase each year."}],
        }],
    }

    records = build_records(inspection)

    assert "Bars increase each year." in records[1]["content"]
    assert "Revenue Growth" in records[1]["content"]
    assert records[1]["content_type"] == "chart"
