# Evaluation

The project uses `evaluation/questions.json` as a starter benchmark. Each case
contains a question, manually verified answer, expected source page, and content
type. The evaluation layer measures two important outcomes:

- Answer accuracy: whether the expected answer appears in the generated answer.
- Source accuracy: whether the expected page is included in the cited sources.

The starter file contains five representative questions. Before the final review,
we will expand it to at least 20 questions covering tables, charts, OCR, images,
comparisons, and calculations.
