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


def generate_answer(question: str, retrieved: list[dict[str, object]]) -> dict[str, object]:
    """Ask Gemini to answer only from retrieved evidence."""

    sources = sorted({record["page_number"] for record in retrieved})
    if not retrieved:
        return {"status": "no_results", "answer": "I could not find relevant information in the document.", "sources": []}
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        answer = "A Gemini API key is not configured. Review the retrieved sources below."
        return {"status": "retrieval_only", "answer": _ensure_page_citation(answer, sources), "sources": sources}
    evidence = "\n\n".join(f"[Page {r['page_number']} | {r['content_type']}]\n{r['content']}" for r in retrieved)
    calculation = numeric_hint(question, retrieved)
    prompt = ("Answer the user's question using only the evidence below. If the evidence does not contain the answer, say that clearly. "
              "For numerical questions, preserve exact values. Cite sources like [Page 2].\n\n"
              f"Question: {question}\n\nEvidence:\n{evidence}\n\n{calculation or ''}")
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=os.getenv("VISION_MODEL", "gemini-3.5-flash-lite"), contents=prompt)
        answer = response.text or "No answer returned."
        return {"status": "completed", "answer": _ensure_page_citation(answer, sources), "sources": sources}
    except Exception as error:
        answer = f"Answer generation failed: {error}"
        return {"status": "failed", "answer": _ensure_page_citation(answer, sources), "sources": sources}
