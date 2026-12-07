from backend.evaluation import compare_summaries


def test_compare_summaries_reports_multimodal_improvement():
    result = compare_summaries(
        {"answer_accuracy": 85.0, "source_accuracy": 90.0},
        {"answer_accuracy": 60.0, "source_accuracy": 70.0},
    )

    assert result == {"answer_accuracy_delta": 25.0, "source_accuracy_delta": 20.0}
