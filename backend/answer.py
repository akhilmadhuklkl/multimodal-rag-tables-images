"""Grounded answer generation over retrieved document records."""

import os
import re

from backend.numeric import numeric_hint


def _ensure_page_citation(answer: str, sources: list[object]) -> str:
    """Add a compact provenance footer when the model omitted page citations."""

    if not sources or re.search(r"\[Page\s+\d+\]", answer):
        return answer
    pages = ", ".join(f"[Page {page}]" for page in sources)
    return f"{answer.rstrip()}\n\nSources: {pages}"


def _include_calculation(answer: str, calculation: str | None) -> str:
    """Keep a verified deterministic calculation visible in the final answer."""

    if not calculation or calculation.lower() in answer.lower():
        return answer
    return f"{answer.rstrip()}\n\n{calculation}"


def _content_guidance(retrieved: list[dict[str, object]]) -> str:
    """Return answer instructions tailored to the retrieved evidence types."""

    types = {str(record.get("content_type")) for record in retrieved}
    guidance = []
    if "table" in types:
        guidance.append("For tables, preserve exact values and row/column relationships.")
    if "image" in types or "chart" in types:
        guidance.append("For charts or figures, use only visible titles, labels, trends, and values; do not guess.")
    if "ocr" in types:
        guidance.append("For OCR evidence, tolerate minor recognition errors but quote the visible wording carefully.")
    return " ".join(guidance)


def generate_answer(question: str, retrieved: list[dict[str, object]]) -> dict[str, object]:
    """Ask Gemini to answer only from retrieved evidence."""

    sources = sorted({record["page_number"] for record in retrieved})
    if not retrieved:
        return {"status": "no_results", "answer": "I could not find relevant information in the document.", "sources": []}
    api_key = os.getenv("GEMINI_API_KEY")
    calculation = numeric_hint(question, retrieved)
    if not api_key:
        answer = _include_calculation("A Gemini API key is not configured. Review the retrieved sources below.", calculation)
        return {"status": "retrieval_only", "answer": _ensure_page_citation(answer, sources), "sources": sources}
    evidence = "\n\n".join(f"[Page {r['page_number']} | {r['content_type']}]\n{r['content']}" for r in retrieved)
    prompt = ("Answer the user's question using only the evidence below. If the evidence does not contain the answer, say that clearly. "
              "For numerical questions, preserve exact values. Cite sources like [Page 2].\n\n"
              f"{_content_guidance(retrieved)}\n\n"
              f"Question: {question}\n\nEvidence:\n{evidence}\n\n{calculation or ''}")
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=os.getenv("VISION_MODEL", "gemini-3.5-flash-lite"), contents=prompt)
        answer = _include_calculation(response.text or "No answer returned.", calculation)
        return {"status": "completed", "answer": _ensure_page_citation(answer, sources), "sources": sources}
    except Exception as error:
        answer = _include_calculation(f"Answer generation failed: {error}", calculation)
        return {"status": "failed", "answer": _ensure_page_citation(answer, sources), "sources": sources}
