"""Evaluation metrics for answer accuracy and source correctness."""

import re
from collections.abc import Callable


def normalize_answer(value: str) -> str:
    """Normalize an answer for a forgiving exact-match comparison."""

    return re.sub(r"[^a-z0-9.%-]+", " ", value.lower()).strip()


def evaluate_prediction(case: dict[str, object], prediction: dict[str, object]) -> dict[str, object]:
    answer = normalize_answer(str(prediction.get("answer", "")))
    expected = normalize_answer(str(case["expected_answer"]))
    return {
        "question": case["question"],
        "content_type": case.get("content_type", "unknown"),
        "expected_answer": case["expected_answer"],
        "answer_match": expected in answer,
        "source_match": case["expected_page"] in prediction.get("sources", []),
        "expected_page": case["expected_page"],
        "sources": prediction.get("sources", []),
        "answer": prediction.get("answer", ""),
    }


def summarize_evaluation(results: list[dict[str, object]]) -> dict[str, float | int]:
    """Calculate answer and source accuracy percentages."""

    total = len(results)
    if not total:
        return {"total_questions": 0, "answer_accuracy": 0.0, "source_accuracy": 0.0}
    return {
        "total_questions": total,
        "answer_accuracy": round(sum(result["answer_match"] for result in results) / total * 100, 2),
        "source_accuracy": round(sum(result["source_match"] for result in results) / total * 100, 2),
    }


def run_evaluation(index, questions: list[dict[str, object]], answer_function: Callable) -> dict[str, object]:
    """Run benchmark questions against an index and return a report."""

    results = []
    for case in questions:
        retrieved = index.search(case["question"], limit=8)
        prediction = answer_function(case["question"], retrieved)
        results.append({"id": case.get("id"), **evaluate_prediction(case, prediction)})
    categories = {}
    for result in results:
        category = str(result["content_type"])
        categories.setdefault(category, []).append(result)
    category_metrics = {
        category: summarize_evaluation(category_results)
        for category, category_results in categories.items()
    }
    return {"summary": summarize_evaluation(results), "by_content_type": category_metrics, "results": results}


def compare_summaries(multimodal: dict[str, float | int], text_only: dict[str, float | int]) -> dict[str, float]:
    """Return accuracy improvements from multimodal RAG over a baseline."""

    return {
        "answer_accuracy_delta": round(float(multimodal["answer_accuracy"]) - float(text_only["answer_accuracy"]), 2),
        "source_accuracy_delta": round(float(multimodal["source_accuracy"]) - float(text_only["source_accuracy"]), 2),
    }
