# API reference

The local FastAPI server runs at `http://localhost:8000`.
Every API response includes an `X-Request-ID` header for troubleshooting. A
client may provide its own request ID, or the backend will generate one.

## Health and history

### `GET /api/health`

Checks that the backend is running and reports the number of loaded indexes.

```json
{"status":"ok","service":"multimodal-rag-api","loaded_indexes":0}
```

### `GET /api/documents`

Lists active documents. Add `?include_archived=true` to include archived entries.

### `POST /api/documents/{document_id}/rename?name=Annual%20Report`

Updates a document's display name without changing its UUID, PDF, media, or saved index.

### `POST /api/documents/{document_id}/favorite?favorite=true`

Sets or clears a document's favorite marker in the local history registry.

### `POST /api/documents/{document_id}/tags?tags=finance,research`

Replaces a document's comma-separated history tags.

### `GET /api/documents/{document_id}/download`

Downloads the original uploaded PDF after validating its document identifier.

### `GET /api/metrics`

Returns average timing metrics for inspection, indexing, search, and question answering.

## Document lifecycle

### `POST /api/documents/upload`

Uploads one PDF using multipart form data. The application accepts PDF files up to 25 MB.
Repeated uploads of the same file are detected using a SHA-256 checksum and
return the existing document metadata instead of creating a duplicate.
New uploads also record an UTC `uploaded_at` timestamp in document history.

```powershell
curl.exe -F "file=@data/demo/multimodal_demo_report.pdf" http://localhost:8000/api/documents/upload
```

### `GET /api/documents/{document_id}/inspect`

Extracts page text, OCR results, tables, image metadata, and page numbers.

### `POST /api/documents/{document_id}/describe-images`

Runs optional Gemini vision descriptions for extracted images and charts.

### `GET /api/documents/{document_id}/records`

Returns unified text, OCR, table, and image records with source metadata.

### `POST /api/documents/{document_id}/index`

Builds and persists the local vector index.

### `GET /api/documents/{document_id}/status`

Returns the current processing status, such as `uploaded`, `inspected`, `described`,
`ready`, or `failed`.

### `GET /api/documents/{document_id}/workspace`

Reloads a document inspection and restores its saved index.

## Search and answers

### `GET /api/documents/{document_id}/search?q=question`

Returns the most relevant records and similarity scores. Very weak matches are
filtered out so the answer generator does not receive unrelated evidence.

Questions must contain 1–500 non-whitespace characters, are trimmed at the API boundary, and `limit` must be between 1 and 20.

### `POST /api/documents/{document_id}/ask?q=question`

Retrieves evidence and generates a grounded Gemini answer with source pages.

Example response shape. The answer includes a `Sources:` page-citation footer
if the model does not include an inline citation itself:

```json
{
  "query": "What was the revenue in 2024?",
  "answer": "The revenue was 180 [Page 2].",
  "sources": [2],
  "retrieved": []
}
```

## Evaluation and organization

### `POST /api/documents/{document_id}/evaluate`

Runs the 25-question benchmark against multimodal RAG and the text-only baseline.
The response includes a UTC `generated_at` timestamp for tracking benchmark runs.
Each per-question result includes the expected answer used for comparison.
It also includes the actual source pages returned by retrieval.

### `POST /api/documents/{document_id}/archive`

Archives a document without deleting its files.

### `POST /api/documents/{document_id}/restore`

Restores an archived document.

### `DELETE /api/documents/{document_id}`

Permanently deletes an archived document, its PDF, extracted media, index, and metadata.
Active documents must be archived first.
