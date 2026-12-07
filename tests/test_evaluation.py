from backend.evaluation import evaluate_prediction, summarize_evaluation


def test_evaluate_prediction_checks_answer_and_source():
    case = {"question": "Revenue?", "expected_answer": "180", "expected_page": 2}
    prediction = {"answer": "The revenue was 180 [Page 2].", "sources": [2]}

    result = evaluate_prediction(case, prediction)

    assert result["answer_match"] is True
    assert result["source_match"] is True


def test_summarize_evaluation_returns_percentages():
    summary = summarize_evaluation([
        {"answer_match": True, "source_match": True},
        {"answer_match": False, "source_match": True},
    ])

    assert summary == {"total_questions": 2, "answer_accuracy": 50.0, "source_accuracy": 100.0}
