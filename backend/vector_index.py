"""Local TF-IDF vector index used as the first retrieval baseline."""

from dataclasses import dataclass
from pathlib import Path
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MIN_RELEVANCE_SCORE = 0.05


@dataclass
class VectorIndex:
    """An in-memory searchable index with record provenance preserved."""

    records: list[dict[str, object]]
    vectorizer: TfidfVectorizer
    matrix: object

    @classmethod
    def build(cls, records: list[dict[str, object]]) -> "VectorIndex":
        texts = [str(record.get("content", "")) for record in records]
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        matrix = vectorizer.fit_transform(texts or [""])
        return cls(records, vectorizer, matrix)

    def search(self, query: str, limit: int = 5) -> list[dict[str, object]]:
        """Return the highest-scoring records for a user query."""

        if not query.strip() or not self.records:
            return []
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix)[0]
        ranked_indices = scores.argsort()[::-1][:limit]
        results = []
        for index in ranked_indices:
            score = float(scores[index])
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
