from backend.evaluation import run_evaluation
from backend.vector_index import VectorIndex


def test_run_evaluation_returns_summary_and_per_question_results():
    index = VectorIndex.build([{"record_id": "r1", "content": "Revenue was 180."}])
    questions = [{"id": "q1", "question": "revenue", "expected_answer": "180", "expected_page": 2}]

    def answer_function(question, retrieved):
        return {"answer": "Revenue was 180.", "sources": [2]}

    report = run_evaluation(index, questions, answer_function)

    assert report["summary"]["answer_accuracy"] == 100.0
    assert report["results"][0]["id"] == "q1"
    assert report["by_content_type"]["unknown"]["total_questions"] == 1
