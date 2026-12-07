from backend.vector_index import VectorIndex


def test_vector_index_returns_relevant_record_with_score():
    records = [
        {"record_id": "revenue", "content": "Revenue increased in 2024."},
        {"record_id": "employees", "content": "The company hired more employees."},
    ]

    results = VectorIndex.build(records).search("2024 revenue", limit=1)

    assert results[0]["record_id"] == "revenue"
    assert results[0]["score"] > 0


def test_vector_index_ignores_weak_matches():
    records = [{"record_id": "revenue", "content": "Revenue increased in 2024."}]

    results = VectorIndex.build(records).search("unrelated astronomy topic")

    assert results == []
