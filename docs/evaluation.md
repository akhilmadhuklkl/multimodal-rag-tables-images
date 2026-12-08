# Evaluation

The project uses `evaluation/questions.json` as a starter benchmark. Each case
contains a question, manually verified answer, expected source page, and content
type. The evaluation layer measures two important outcomes:

- Answer accuracy: whether the expected answer appears in the generated answer.
- Source accuracy: whether the expected page is included in the cited sources.

The benchmark now contains 25 questions covering tables, charts, OCR, images,
comparisons, calculations, and source selection.

The comparison helper reports how much multimodal RAG improves answer and source
accuracy over a text-only baseline.

The evaluation endpoint now runs both indexes against the same 25 questions and
returns the multimodal report, the text-only baseline report, and the accuracy
improvement between them.

The API endpoint `POST /api/documents/{document_id}/evaluate` runs the benchmark
against an indexed document and returns both the summary metrics and the result
for every question.

To create the local demo document, run:

```powershell
python scripts/create_demo_pdf.py
```

The generated PDF is intentionally ignored by Git because it is a local test artifact.

To run the full benchmark locally:

```powershell
python scripts/create_demo_pdf.py
python scripts/run_demo_evaluation.py
```

If `GEMINI_API_KEY` is configured, the command generates answers with Gemini;
otherwise it still exercises retrieval and reports the fallback behavior.

The end-to-end test in `tests/test_e2e.py` verifies the complete backend flow:
upload, inspection, indexing, retrieval, and grounded-answer fallback.

## Latest local benchmark observation

After expanding the benchmark to 25 questions, a local run produced 40%
multimodal answer accuracy versus 16% for the text-only baseline. Both
approaches produced 84% source accuracy. Results can vary with the configured
Gemini response, but this run demonstrated a 24-point answer-accuracy
improvement from the multimodal pipeline.
