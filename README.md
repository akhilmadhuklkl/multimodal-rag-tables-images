# Multimodal RAG for Tables and Images

Project 11 in my AI Engineering learning journey.

This project is a local Retrieval-Augmented Generation (RAG) system that answers questions from PDFs containing text, tables, charts, and images while showing the original source page.

## Capabilities

- Extract text, tables, and images from PDFs
- Preserve table structure
- Generate descriptions for charts and figures
- Retrieve the most relevant source for a question
- Answer numerical questions with citations
- Compare multimodal RAG with text-only RAG

## Stack

- Python and FastAPI backend
- React and Vite frontend
- PyMuPDF
- pandas
- Local TF-IDF and exact-term retrieval, with optional semantic embeddings
- Vision-capable language model

## Project status

The local workflow is complete: upload, PDF inspection, OCR fallback, table and
image extraction, optional Gemini descriptions, retrieval, grounded answers,
evaluation, history management, and a custom React UI. Deployment is intentionally
postponed.

## Getting started

See [`docs/roadmap.md`](docs/roadmap.md) for the learning plan and
[`docs/development.md`](docs/development.md) for complete local setup instructions.
See [`docs/api.md`](docs/api.md) for endpoint documentation and examples.
See [`docs/project-status.md`](docs/project-status.md) for the current completion checklist and postponed work.
See [`docs/release-checklist.md`](docs/release-checklist.md) for the local demonstration and sharing checklist.
See [`docs/architecture.md`](docs/architecture.md) for the system flow and component responsibilities.
See [`docs/portfolio.md`](docs/portfolio.md) for interview and portfolio talking points.

Run `./scripts/verify_project.ps1` from the repository root to run the backend
tests and build the frontend.

GitHub Actions runs the Python tests and frontend build automatically on pushes and pull requests.

## Development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Terminal 1: backend
uvicorn backend.main:app --reload --port 8000

# Terminal 2: frontend
cd frontend
npm install
npm run dev
```

Copy `.env.example` to `.env` when local configuration is needed. Do not commit secrets or private PDFs.

For optional image and chart descriptions, create a free-tier Gemini API key in
[Google AI Studio](https://aistudio.google.com/app/apikey), place it in `.env` as
`GEMINI_API_KEY`, and keep the key private.
