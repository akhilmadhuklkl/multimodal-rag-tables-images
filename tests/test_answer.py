from backend.answer import generate_answer


def test_generate_answer_reports_missing_evidence():
    result = generate_answer("What is the revenue?", [])

    assert result["status"] == "no_results"
    assert result["sources"] == []
