# Local development guide

## 1. Install Python dependencies

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 2. Configure Gemini locally

Copy `.env.example` to `.env` and add the free-tier Gemini key from Google AI
Studio. Keep `.env` local; it is ignored by Git.

## 3. Start the backend

Open Terminal 1:

```powershell
uvicorn backend.main:app --reload --port 8000
```

The backend health check is available at:

```text
http://localhost:8000/api/health
```

## 4. Start the frontend

Open Terminal 2:

```powershell
cd frontend
npm install
npm run dev
```

If port 8000 is unavailable, start the backend on another port and set
`VITE_API_BASE_URL` before starting Vite, for example:

```powershell
$env:VITE_API_BASE_URL = "http://localhost:8001"
npm run dev
```

Open the Vite URL shown in the terminal, normally `http://localhost:5173`.

## 5. Create and evaluate the demo PDF

From the repository root:

```powershell
python scripts/create_demo_pdf.py
python scripts/run_demo_evaluation.py
```

The demo runner performs image description before indexing so its benchmark
matches the multimodal workflow used by the application UI.
It also prints content-type metrics to help diagnose chart, OCR, image, and
source-question performance.

## 6. Run checks

```powershell
python -m pytest --basetemp .pytest-tmp -q
cd frontend
npm run build
```

## Troubleshooting

- If the UI says the backend is offline, confirm that Uvicorn is running on port 8000.
- If image descriptions are skipped, check that `GEMINI_API_KEY` is set in `.env`.
- If a document cannot be reopened, check that its local PDF and saved index still exist.
- If native table detection is unavailable, simple Year/Revenue text tables use a fallback parser.
- If Tesseract is unavailable, scanned image pages remain searchable with explicit OCR-fallback metadata.
- Semantic embeddings are opt-in with `EMBEDDING_PROVIDER=semantic`; the small
  `all-MiniLM-L6-v2` model is used and cached once, while the default hybrid
  mode avoids downloading a model.
- Configure trusted browser origins with comma-separated `CORS_ORIGINS`; the
  default allows only the local Vite frontend.
- Request IDs are included in structured `request_completed` log events.
- Frontend API errors display the response request ID when the backend provides one, so visible failures can be matched to server logs.
- Automated coverage verifies that the response header and completion log contain the same request ID.
- Requests without a client-supplied ID receive a generated UUID automatically.

## Full verification

From the repository root, run `./scripts/verify_project.ps1` to execute the
backend test suite and build the frontend from the correct working directories.
GitHub Actions also checks patch whitespace alongside the test and build jobs.
- Never commit `.env`, private PDFs, generated media, or local vector indexes.
