from backend.vector_index import VectorIndex


def test_vector_index_can_be_saved_and_loaded(tmp_path):
    original = VectorIndex.build([{"record_id": "r1", "content": "annual revenue"}])
    path = tmp_path / "index.pkl"
    original.save(path)

    restored = VectorIndex.load(path)

    assert restored.search("revenue", limit=1)[0]["record_id"] == "r1"
