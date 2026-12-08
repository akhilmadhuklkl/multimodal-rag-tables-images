# Roadmap

## Milestone 1: Repository and environment

- Create the project structure
- Add dependency management
- Add a custom React/Vite application shell (completed)

## Milestone 2: PDF inspection

- Extract page text (completed initial version)
- Add optional OCR fallback for scanned pages (completed initial version)
- Generate optional vision descriptions for extracted images (completed initial version)
- Detect tables and images (initial table and image extraction added)
- Add table-detection fallback strategies and row normalization (completed)
- Preserve page and source metadata (completed)

## Milestone 3: Multimodal indexing

- Convert text, tables, OCR, and images into searchable records (completed initial version)
- Build a local vector index and search endpoint (completed baseline version)
- Filter weak retrieval matches before answer generation (completed)
- Generate grounded answers with source citations (completed initial version)
- Add deterministic numerical hints for table questions (completed initial version)
- Generate image and chart descriptions (completed initial version)
- Store embeddings and metadata (completed baseline version)
- Persist local indexes across backend restarts (completed baseline version)
- Track document-processing status from upload to ready (completed)
- Capture processing failures with user-readable details (completed)
- Add local document history registry (completed)
- Add safe document archiving (completed)
- Add confirmed deletion for archived documents (completed)
- Validate document identifiers before local file operations (completed)
- Return clear client errors for invalid document IDs (completed)
- Validate API question and result-limit parameters (completed)
- Add safe structured backend logging (completed)
- Measure processing and question-answering time (completed baseline)

## Milestone 4: Question answering

- Retrieve relevant content (completed)
- Pass original tables or images when needed (completed via preserved records and vision descriptions)
- Return source page references (completed)
- Allow users to copy grounded answers from the custom UI (completed)
- Link retrieved evidence back to its source page in the UI (completed)
- Show question-length guidance before API submission (completed)
- Prevent blank question submissions in the UI (completed)
- Validate PDF type and size before upload (completed)
- Prevent duplicate uploads while processing (completed)
- Reject whitespace-only API questions (completed)
- Explain empty retrieval results in the custom UI (completed)
- Cover saved-index workspace reopening in the end-to-end test (completed)
- Cover missing saved-index workspace errors (completed)
- Cover workspace document-ID safety validation (completed)
- Report loaded indexes from the health endpoint (completed)
- Show loaded-index count in the custom UI (completed)
- Normalize question whitespace before retrieval (completed)
- Recover simple text tables when native detection is unavailable (completed)
- Add deterministic year lookup and change calculations (completed)
- Preserve verified calculations in final answers (completed)
- Show source-accuracy metrics in the evaluation UI (completed)
- Show source-accuracy improvement in the evaluation UI (completed)
- Allow evaluation reports to be downloaded as JSON (completed)
- Timestamp evaluation reports for run comparison (completed)
- Display evaluation timestamp in the custom UI (completed)
- Show benchmark questions in per-question evaluation rows (completed)
- Clear stale evaluation reports when switching documents (completed)
- Show evaluated question count in the benchmark summary (completed)
- Format positive and negative evaluation deltas accurately (completed)
- Show correct-answer count in the benchmark summary (completed)
- Show correct-source count in the benchmark summary (completed)
- Show expected source pages in evaluation rows (completed)
- Show expected benchmark answers in evaluation rows (completed)
- Show generated answers in expandable evaluation details (completed)
- Show actual cited pages in evaluation details (completed)
- Show answer-failure count in benchmark summary (completed)
- Show source-failure count in benchmark summary (completed)
- Report evaluation metrics by content type (completed)
- Display content-type metrics in the evaluation UI (completed)
- Print content-type metrics from the demo benchmark (completed)
- Preserve page text as searchable fallback for undescribed images (completed)
- Preserve scanned pages when OCR is unavailable (completed)
- Use content-type-aware instructions for grounded answers (completed)
- Combine TF-IDF similarity with exact-term overlap for stronger local retrieval (completed)
- Strengthen chart and figure vision descriptions (completed)
- Preview retrieved image evidence in the custom UI (completed)
- Run vision description during demo evaluation (completed)
- Ensure generated answers visibly cite source pages (completed)

## Milestone 5: Evaluation

- Create 25 table, chart, OCR, image, and source questions (completed)
- Compare against text-only RAG (completed)
- Measure exact numerical matches and source correctness (completed)
