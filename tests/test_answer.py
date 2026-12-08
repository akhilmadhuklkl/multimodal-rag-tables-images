from backend.answer import _content_guidance, generate_answer


def test_generate_answer_reports_missing_evidence():
    result = generate_answer("What is the revenue?", [])

    assert result["status"] == "no_results"
    assert result["sources"] == []


def test_generate_answer_includes_sources_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    result = generate_answer("What is the revenue?", [{"page_number": 2, "content_type": "table", "content": "| Revenue |\n| --- |\n| 180 |"}])

    assert result["status"] == "retrieval_only"
    assert "[Page 2]" in result["answer"]


def test_generate_answer_keeps_verified_numeric_hint(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    result = generate_answer("What was the revenue in 2024?", [{"page_number": 2, "content_type": "table", "content": "| Year | Revenue |\n| --- | --- |\n| 2024 | 180 |"}])

    assert "value for 2024 is 180" in result["answer"]


def test_content_guidance_covers_table_chart_and_ocr_records():
    guidance = _content_guidance([
        {"content_type": "table"},
        {"content_type": "image"},
        {"content_type": "ocr"},
    ])

    assert "exact values" in guidance
    assert "do not guess" in guidance
    assert "OCR evidence" in guidance
