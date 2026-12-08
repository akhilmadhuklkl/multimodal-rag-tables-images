# Portfolio and interview guide

## One-line description

Built a multimodal RAG application that answers questions from PDFs containing
text, tables, charts, images, and scanned pages while showing the source page.

## Problem

Traditional text-only PDF RAG often breaks tables, loses chart meaning, and
cannot answer questions from scanned pages. This project keeps structured
evidence intact and combines text, tables, OCR, image descriptions, and source
metadata.

## Technical highlights

- FastAPI backend with a custom React/Vite interface.
- PyMuPDF extraction with table fallback and OCR preprocessing.
- Gemini vision descriptions for charts and figures.
- Persistent hybrid retrieval using TF-IDF and exact-term overlap.
- Optional storage-conscious local semantic embeddings.
- Deterministic numeric checks for table lookups and calculations.
- Page-cited grounded answers and source previews.
- 25-question multimodal versus text-only evaluation benchmark.

## Results

The latest local benchmark reached 40% multimodal answer accuracy versus 16%
for the text-only baseline. Multimodal source accuracy reached 100% versus 96%
for the text-only baseline. The project has 60 automated tests and a passing
frontend production build.

## Important tradeoffs

- TF-IDF remains the default because it is fast, local, and predictable.
- Semantic embeddings are opt-in to avoid unnecessary storage consumption.
- Gemini vision is optional; the system remains usable without an API key.
- Deployment, authentication, and hosted storage are deliberately postponed.

## Interview answer

“I built a multimodal RAG system for PDFs where plain text retrieval is not
enough. The pipeline extracts text, preserves tables, extracts images, applies
OCR to scanned pages, and optionally describes charts with Gemini. I convert
those outputs into provenance-aware records and retrieve them with a local
hybrid index. For numerical questions, I verify table calculations
deterministically before generating a cited answer. I compared it with a
text-only baseline and measured both answer accuracy and source correctness.”
