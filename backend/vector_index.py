"""Local TF-IDF vector index used as the first retrieval baseline."""

from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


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
            if score <= 0:
                continue
            result = dict(self.records[index])
            result["score"] = round(score, 4)
            results.append(result)
        return results
