# Architecture overview

The application is a local multimodal RAG system with a React/Vite frontend and
a FastAPI backend.

## Request flow

```text
React UI
  -> FastAPI upload endpoint
  -> PDF inspection
       -> selectable text
       -> structured tables
       -> embedded images and charts
       -> OCR fallback for scanned pages
       -> optional Gemini vision descriptions
  -> unified records with page provenance
  -> local persistent retrieval index
  -> hybrid search and source filtering
  -> deterministic numeric checks
  -> grounded Gemini answer with page citations
  -> UI answer, evidence, and evaluation report
```

## Main components

- `frontend/`: custom document workspace, history table, search, answers, source previews, and evaluation reports.
- `backend/pdf_parser.py`: page-level PDF inspection and metadata.
- `backend/table_extractor.py`: native table detection plus text-table fallback.
- `backend/ocr.py`: optional Tesseract OCR with image preprocessing.
- `backend/vision.py`: optional Gemini descriptions for charts and figures.
- `backend/records.py`: unified searchable records with provenance.
- `backend/vector_index.py`: persisted hybrid TF-IDF/exact-term retrieval with optional local semantic embeddings.
- `backend/answer.py`: grounded answer generation, citations, and verified numeric hints.
- `backend/evaluation.py`: 25-question multimodal versus text-only benchmark.
- `backend/document_store.py`: local document history, names, tags, favorites, archive, and restore state.

## Storage model

PDFs are stored under `data/raw/`, extracted media under `data/processed/`,
document metadata under the local registry, and indexes under `chroma_db/`.
These paths are ignored by Git and remain local during this phase.
