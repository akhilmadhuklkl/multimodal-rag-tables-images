"""Local TF-IDF vector index used as the first retrieval baseline."""

from dataclasses import dataclass
from pathlib import Path
import pickle
import re
import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MIN_RELEVANCE_SCORE = 0.05
_semantic_models = {}


def _get_semantic_model(name: str):
    if name not in _semantic_models:
        from sentence_transformers import SentenceTransformer
        _semantic_models[name] = SentenceTransformer(name)
    return _semantic_models[name]


@dataclass
class VectorIndex:
    """An in-memory searchable index with record provenance preserved."""

    records: list[dict[str, object]]
    vectorizer: TfidfVectorizer
    matrix: object
    embedding_provider: str = "hybrid"
    semantic_matrix: object = None
    semantic_model_name: str | None = None

    @classmethod
    def build(cls, records: list[dict[str, object]]) -> "VectorIndex":
        texts = [str(record.get("content", "")) for record in records]
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        matrix = vectorizer.fit_transform(texts or [""])
        provider = os.getenv("EMBEDDING_PROVIDER", "hybrid").lower()
        if provider == "semantic":
            model_name = os.getenv("SEMANTIC_MODEL", "all-MiniLM-L6-v2")
            try:
                semantic_matrix = _get_semantic_model(model_name).encode(texts or [""], normalize_embeddings=True)
                return cls(records, vectorizer, matrix, provider, semantic_matrix, model_name)
            except Exception:
                provider = "hybrid"
        return cls(records, vectorizer, matrix, provider)

    def search(self, query: str, limit: int = 5) -> list[dict[str, object]]:
        """Return the highest-scoring records for a user query."""

        if not query.strip() or not self.records:
            return []
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix)[0]
        query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
        hybrid_scores = []
        semantic_scores = None
        if self.embedding_provider == "semantic" and self.semantic_matrix is not None and self.semantic_model_name:
            try:
                semantic_query = _get_semantic_model(self.semantic_model_name).encode([query], normalize_embeddings=True)
                semantic_scores = cosine_similarity(semantic_query, self.semantic_matrix)[0]
            except Exception:
                semantic_scores = None
        for index, score in enumerate(scores):
            record_terms = set(re.findall(r"[a-z0-9]+", str(self.records[index].get("content", "")).lower()))
            overlap = len(query_terms & record_terms) / max(len(query_terms), 1)
            if semantic_scores is not None:
                hybrid_scores.append(float(semantic_scores[index]) * 0.8 + overlap * 0.2)
            else:
                hybrid_scores.append(float(score) * 0.8 + overlap * 0.2)
        ranked_indices = sorted(range(len(hybrid_scores)), key=lambda index: hybrid_scores[index], reverse=True)[:limit]
        results = []
        for index in ranked_indices:
            score = hybrid_scores[index]
            # A zero/near-zero cosine score is not useful evidence for RAG.
            if score < MIN_RELEVANCE_SCORE:
                continue
            result = dict(self.records[index])
            result["score"] = round(score, 4)
            results.append(result)
        return results

    def save(self, path: str | Path) -> None:
        """Persist the vectorizer, matrix, and records locally."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("wb") as file:
            pickle.dump(self, file)

    @classmethod
    def load(cls, path: str | Path) -> "VectorIndex":
        """Load a previously persisted index."""
        with Path(path).open("rb") as file:
            index = pickle.load(file)
        if not isinstance(index, cls):
            raise ValueError("Invalid vector index file.")
        return index
