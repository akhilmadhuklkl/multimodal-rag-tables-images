# Project 11 status

The local MVP for Multimodal RAG for Tables and Images is complete. Deployment is intentionally postponed, as planned.

## Completed workflow

- Upload and validate PDF files.
- Inspect page text, tables, images, and scanned pages with OCR fallback.
- Generate optional Gemini descriptions for figures and charts.
- Ask the vision model for chart titles, labels, trends, and visible values without guessing.
- Preserve page, file, table, and image provenance.
- Build and persist a local TF-IDF retrieval index.
- Rank retrieval with a lightweight hybrid TF-IDF and exact-term strategy.
- Support opt-in small local semantic embeddings with hybrid fallback.
- Retrieve grounded evidence and generate cited answers.
- Provide deterministic numerical hints for common table questions.
- Compare multimodal retrieval with a text-only baseline across 25 benchmark questions.
- Track timing metrics, document history, processing failures, archiving, restoration, and deletion.
- Use a custom React/Vite UI with source-page links, health status, validation, and answer copying.
- Preview retrieved chart and figure thumbnails alongside their descriptions.
- Combine vision descriptions with available page or OCR text in searchable image records.
- Classify chart evidence separately so chart-specific retrieval guidance can apply.
- Preprocess scanned pages with grayscale and contrast enhancement before OCR.
- Maintain traceable request IDs from browser errors through structured backend logs.
- Organize history with display names, favorites, tags, upload dates, file sizes, filtering, sorting, archive/restore, and original-PDF downloads.

The latest 25-question local benchmark reached 40% multimodal answer accuracy
versus 16% for the text-only baseline. Multimodal source accuracy reached 100%
versus 96% for the text-only baseline.

The current automated verification suite contains 61 passing tests, and the
custom frontend production build completes successfully.

## Verification commands

```powershell
python -m pytest --basetemp .pytest-tmp -q
cd frontend
npm run build
```

Or run the combined PowerShell helper from the repository root:

```powershell
./scripts/verify_project.ps1
```

## Deliberately postponed

- Production deployment.
- Hosted database or hosted vector store.
- Authentication and multi-user access.
- Larger-scale semantic embedding infrastructure.
