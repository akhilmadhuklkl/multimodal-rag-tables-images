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


def test_vector_index_hybrid_score_rewards_exact_terms():
    records = [
        {"record_id": "table", "content": "Revenue 2024 table value 180."},
        {"record_id": "text", "content": "The report discusses business performance."},
    ]

    results = VectorIndex.build(records).search("revenue 2024", limit=1)

    assert results[0]["record_id"] == "table"


def test_vector_index_supports_opt_in_semantic_provider(monkeypatch):
    class FakeModel:
        def encode(self, texts, normalize_embeddings=True):
            return [[1.0] for _ in texts]

    monkeypatch.setenv("EMBEDDING_PROVIDER", "semantic")
    monkeypatch.setattr("backend.vector_index._get_semantic_model", lambda name: FakeModel())

    index = VectorIndex.build([{"record_id": "r1", "content": "revenue"}])

    assert index.embedding_provider == "semantic"
    assert index.search("revenue", limit=1)[0]["record_id"] == "r1"
