import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function apiErrorMessage(response, fallback, detail) {
  const requestId = response.headers.get("X-Request-ID");
  const message = detail || fallback;
  return requestId ? `${message} (Request ID: ${requestId})` : message;
}

function App() {
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [inspection, setInspection] = useState(null);
  const [documentId, setDocumentId] = useState("");
  const [question, setQuestion] = useState("");
  const [results, setResults] = useState([]);
  const [searched, setSearched] = useState(false);
  const [answer, setAnswer] = useState(null);
  const [copied, setCopied] = useState(false);
  const [searching, setSearching] = useState(false);
  const [evaluation, setEvaluation] = useState(null);
  const [evaluating, setEvaluating] = useState(false);
  const [processingStatus, setProcessingStatus] = useState("");
  const [metrics, setMetrics] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [showArchived, setShowArchived] = useState(false);
  const [historyFilter, setHistoryFilter] = useState("");
  const [historySort, setHistorySort] = useState("newest");
  const [actionInProgress, setActionInProgress] = useState("");
  const [backendHealth, setBackendHealth] = useState("checking");
  const [loadedIndexes, setLoadedIndexes] = useState(null);

  function formatDelta(value) {
    return `${value > 0 ? "+" : ""}${value}%`;
  }

  function correctAnswerCount(report) {
    return report.results.filter((result) => result.answer_match).length;
  }

  function correctSourceCount(report) {
    return report.results.filter((result) => result.source_match).length;
  }

  function visibleDocuments() {
    return [...documents]
      .filter((document) => `${document.display_name || ""} ${document.filename} ${(document.tags || []).join(" ")}`.toLowerCase().includes(historyFilter.toLowerCase()))
      .sort((left, right) => {
        if (historySort === "name") return (left.display_name || left.filename).localeCompare(right.display_name || right.filename);
        if (historySort === "favorite") return Number(Boolean(right.favorite)) - Number(Boolean(left.favorite));
        return String(right.uploaded_at || "").localeCompare(String(left.uploaded_at || ""));
      });
  }

  function formatFileSize(bytes) {
    if (!bytes) return "—";
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function formatUploadedAt(value) {
    return value ? new Date(value).toLocaleDateString() : "—";
  }

  function failedAnswerCount(report) {
    return report.summary.total_questions - correctAnswerCount(report);
  }

  function failedSourceCount(report) {
    return report.summary.total_questions - correctSourceCount(report);
  }

  async function checkBackend() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/health`);
      if (!response.ok) throw new Error("Backend unavailable");
      const health = await response.json();
      setBackendHealth("connected");
      setLoadedIndexes(health.loaded_indexes ?? null);
    } catch {
      setBackendHealth("offline");
      setLoadedIndexes(null);
    }
  }

  async function refreshDocuments(includeArchived = showArchived) {
    const response = await fetch(`${API_BASE_URL}/api/documents?include_archived=${includeArchived}`);
    if (response.ok) setDocuments((await response.json()).documents);
  }

  async function reopenDocument(document) {
    setActionInProgress(`open-${document.document_id}`);
    setProcessingStatus("Reopening saved document...");
    try {
      const response = await fetch(`${API_BASE_URL}/api/documents/${document.document_id}/workspace`);
      const result = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(response, "Could not reopen document.", result.detail));
      setDocumentId(document.document_id);
      setInspection(result.inspection);
      setStatus("success");
      setProcessingStatus("Ready for questions");
      setMessage(`${document.filename} reopened.`);
      setAnswer(null);
      setResults([]);
      setEvaluation(null);
      setSearched(false);
    } catch (error) {
      setStatus("error");
      setProcessingStatus("Could not reopen document");
      setMessage(error.message);
    } finally {
      setActionInProgress("");
    }
  }

  async function archiveDocument(documentId) {
    setActionInProgress(`archive-${documentId}`);
    try {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/archive`, { method: "POST" });
    if (!response.ok) { const result = await response.json(); setStatus("error"); setMessage(apiErrorMessage(response, "Could not archive document.", result.detail)); return; }
    setMessage("Document archived.");
    await refreshDocuments();
    } finally { setActionInProgress(""); }
  }

  async function restoreDocument(documentId) {
    setActionInProgress(`restore-${documentId}`);
    try {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/restore`, { method: "POST" });
    if (!response.ok) { const result = await response.json(); setStatus("error"); setMessage(apiErrorMessage(response, "Could not restore document.", result.detail)); return; }
    setMessage("Document restored.");
    await refreshDocuments(true);
    } finally { setActionInProgress(""); }
  }

  async function deleteDocument(documentId) {
    if (!window.confirm("Permanently delete this archived document and its local files?")) return;
    setActionInProgress(`delete-${documentId}`);
    try {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}`, { method: "DELETE" });
    if (!response.ok) { const result = await response.json(); setStatus("error"); setMessage(apiErrorMessage(response, "Could not delete document.", result.detail)); return; }
    setMessage("Document permanently deleted.");
    await refreshDocuments(true);
    } finally { setActionInProgress(""); }
  }

  async function renameDocument(document) {
    const name = window.prompt("Enter a display name for this document:", document.display_name || document.filename);
    if (!name?.trim()) return;
    setActionInProgress(`rename-${document.document_id}`);
    try {
      const response = await fetch(`${API_BASE_URL}/api/documents/${document.document_id}/rename?name=${encodeURIComponent(name)}`, { method: "POST" });
      const result = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(response, "Could not rename document.", result.detail));
      setMessage("Document renamed.");
      await refreshDocuments(showArchived);
    } catch (error) {
      setStatus("error");
      setMessage(error.message);
    } finally {
      setActionInProgress("");
    }
  }

  async function toggleFavorite(document) {
    setActionInProgress(`favorite-${document.document_id}`);
    try {
      const favorite = !document.favorite;
      const response = await fetch(`${API_BASE_URL}/api/documents/${document.document_id}/favorite?favorite=${favorite}`, { method: "POST" });
      const result = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(response, "Could not update favorite.", result.detail));
      await refreshDocuments(showArchived);
    } catch (error) {
      setStatus("error");
      setMessage(error.message);
    } finally {
      setActionInProgress("");
    }
  }

  async function editTags(document) {
    const value = window.prompt("Enter comma-separated tags:", (document.tags || []).join(", "));
    if (value === null) return;
    setActionInProgress(`tags-${document.document_id}`);
    try {
      const response = await fetch(`${API_BASE_URL}/api/documents/${document.document_id}/tags?tags=${encodeURIComponent(value)}`, { method: "POST" });
      const result = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(response, "Could not update tags.", result.detail));
      await refreshDocuments(showArchived);
    } catch (error) { setStatus("error"); setMessage(error.message); } finally { setActionInProgress(""); }
  }

  async function copyAnswer() {
    if (!answer?.answer) return;
    await navigator.clipboard.writeText(answer.answer);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1800);
  }

  useEffect(() => {
    refreshDocuments();
    checkBackend();
    const interval = setInterval(checkBackend, 15000);
    return () => clearInterval(interval);
  }, []);

  async function uploadPdf(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    const maxUploadBytes = 25 * 1024 * 1024;
    if (!file.name.toLowerCase().endsWith(".pdf") || (file.type && file.type !== "application/pdf")) {
      setStatus("error");
      setMessage("Please choose a PDF file.");
      return;
    }
    if (file.size > maxUploadBytes) {
      setStatus("error");
      setMessage("PDF files must be 25 MB or smaller.");
      return;
    }
    setStatus("uploading");
    setProcessingStatus("Uploading PDF...");
    setMessage("");
    setInspection(null);
    setAnswer(null);
    setResults([]);
    setEvaluation(null);
    setSearched(false);
    const formData = new FormData();
    formData.append("file", file);
    try {
      const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
        method: "POST",
        body: formData,
      });
      const result = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(response, "Upload failed.", result.detail));
      const inspectionResponse = await fetch(
        `${API_BASE_URL}/api/documents/${result.document_id}/describe-images`,
        { method: "POST" },
      );
      const inspection = await inspectionResponse.json();
      if (!inspectionResponse.ok) {
        throw new Error(apiErrorMessage(inspectionResponse, "Document inspection failed.", inspection.detail));
      }
      setProcessingStatus("Inspecting pages and extracting content...");
      setDocumentId(result.document_id);
      setInspection(inspection);
      setMessage(`${result.filename} ${result.duplicate ? "already exists and was reused" : "uploaded"}. ${inspection.page_count} page(s) inspected.`);
      const indexResponse = await fetch(
        `${API_BASE_URL}/api/documents/${result.document_id}/index`,
        { method: "POST" },
      );
      if (!indexResponse.ok) throw new Error(apiErrorMessage(indexResponse, "Document indexing failed."));
      const metricsResponse = await fetch(`${API_BASE_URL}/api/metrics`);
      if (metricsResponse.ok) setMetrics((await metricsResponse.json()).metrics);
      setStatus("success");
      setProcessingStatus("Ready for questions");
      await refreshDocuments();
    } catch (error) {
      setStatus("error");
      setProcessingStatus("Processing failed");
      setMessage(error.message);
    }
  }

  async function searchDocument(event) {
    event.preventDefault();
    if (!documentId) return;
    if (!question.trim()) {
      setMessage("Please enter a question before searching.");
      setStatus("error");
      return;
    }
    setSearching(true);
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/documents/${documentId}/ask?q=${encodeURIComponent(question)}`,
        { method: "POST" },
      );
      const result = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(response, "Search failed.", result.detail));
      setResults(result.results);
      setSearched(true);
      setAnswer(result);
      const metricsResponse = await fetch(`${API_BASE_URL}/api/metrics`);
      if (metricsResponse.ok) setMetrics((await metricsResponse.json()).metrics);
    } catch (error) {
      setMessage(error.message);
      setStatus("error");
    } finally {
      setSearching(false);
    }
  }

  async function evaluateDocument() {
    setEvaluating(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/evaluate`, { method: "POST" });
      const result = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(response, "Evaluation failed.", result.detail));
      setEvaluation(result);
    } catch (error) {
      setMessage(error.message);
      setStatus("error");
    } finally {
      setEvaluating(false);
    }
  }

  function downloadEvaluation() {
    if (!evaluation) return;
    const blob = new Blob([JSON.stringify(evaluation, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "multimodal-rag-evaluation.json";
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <main className="app-shell">
      <section className="hero">
        <p className="eyebrow">PROJECT 11 · DOCUMENT INTELLIGENCE</p>
        <h1>Multimodal RAG</h1>
        <p className="subtitle">
          Ask grounded questions about PDFs, tables, charts, and images.
        </p>
        <div className={`health-indicator ${backendHealth}`}>
          <span className="health-dot" /> Backend {backendHealth}
          {loadedIndexes !== null && <span className="health-count"> · {loadedIndexes} index(es)</span>}
        </div>
        <nav className="quick-nav" aria-label="Workspace sections">
          <a href="#document">Document</a>
          <a href="#questions">Questions</a>
          <a href="#evaluation">Evaluation</a>
          <a href="#performance">Performance</a>
        </nav>
      </section>
      {status === "error" && message && <div className="error-banner" role="alert">{message}</div>}
      {inspection && (
        <section className="inspection-panel" id="document">
          <div className="inspection-header">
            <div>
              <p className="section-label">DOCUMENT INSPECTION</p>
              <h2>{inspection.filename}</h2>
            </div>
            <div className="stat-chip">{inspection.page_count} pages</div>
          </div>
          <div className="page-list">
            {inspection.pages.map((page) => (
              <article className="page-card" id={`source-page-${page.page_number}`} key={page.page_number}>
                <div className="page-heading">
                  <strong>Page {page.page_number}</strong>
                  <span>{page.table_count} table(s) · {page.image_count} image(s) · {page.ocr_used ? "OCR" : "Text"}</span>
                </div>
                <p className="page-text">{page.text || "No selectable text detected on this page."}</p>
                {page.tables.map((table) => (
                  <div className="table-preview" key={table.table_number}>
                    <p className="table-title">Table {table.table_number}</p>
                    <table>
                      <tbody>
                        {table.rows.map((row, rowIndex) => (
                          <tr key={rowIndex}>
                            {row.map((cell, cellIndex) => (
                              <td key={cellIndex}>{cell}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ))}
                {page.images.map((image) => (
                  <figure className="image-preview" key={image.filename}>
                    <img
                      src={`${API_BASE_URL}/media/${inspection.filename.replace(/\.pdf$/i, "")}/images/${image.filename}`}
                      alt={`Page ${page.page_number} image ${image.image_number}`}
                    />
                    <figcaption>{image.width} × {image.height} · {image.extension.toUpperCase()}</figcaption>
                    {image.description && <p className="image-description">{image.description}</p>}
                  </figure>
                ))}
              </article>
            ))}
          </div>
        </section>
      )}
      {documentId && (
        <section className="search-panel" id="questions">
          <p className="section-label">DOCUMENT SEARCH</p>
          <h2>Ask about this document</h2>
          <form className="search-form" onSubmit={searchDocument}>
            <input
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Example: What was the revenue in 2024?"
              maxLength={500}
            />
            <button type="submit" disabled={searching}>
              {searching ? "Searching..." : "Search"}
            </button>
          </form>
          <p className="question-count">{question.length}/500 characters</p>
          <button className="evaluation-button" type="button" onClick={evaluateDocument} disabled={evaluating}>
            {evaluating ? "Running benchmark..." : "Run evaluation benchmark"}
          </button>
          {results.length > 0 && (
            <div className="search-results">
              {results.map((result) => (
                <article className="result-card" key={result.record_id}>
                  <div className="result-meta">
                    <strong>{result.content_type.toUpperCase()}</strong>
                    <span>Page {result.page_number} · Score {result.score} · <a href={`#source-page-${result.page_number}`}>View source</a></span>
                  </div>
                  {result.content_type === "image" && result.filename && inspection && (
                    <img
                      className="result-image"
                      src={`${API_BASE_URL}/media/${inspection.filename.replace(/\.pdf$/i, "")}/images/${result.filename}`}
                      alt={`Retrieved image from page ${result.page_number}`}
                    />
                  )}
                  <p>{result.content}</p>
                </article>
              ))}
            </div>
          )}
          {searched && results.length === 0 && (
            <p className="empty-results">No matching evidence was found for this question.</p>
          )}
          {answer && (
            <article className="answer-card">
              <p className="section-label">GROUNDED ANSWER</p>
              <p className="answer-text">{answer.answer}</p>
              <button className="copy-button" type="button" onClick={copyAnswer}>{copied ? "Copied" : "Copy answer"}</button>
              {answer.sources.length > 0 && <p className="answer-sources">Sources: {answer.sources.map((page) => `Page ${page}`).join(", ")}</p>}
            </article>
          )}
          {evaluation && (
            <article className="evaluation-card" id="evaluation">
              <p className="section-label">EVALUATION REPORT</p>
              {evaluation.generated_at && <p className="evaluation-timestamp">Generated {new Date(evaluation.generated_at).toLocaleString()}</p>}
              <button className="evaluation-button" type="button" onClick={downloadEvaluation}>Download JSON report</button>
              <div className="metric-grid">
                <div><strong>{evaluation.multimodal.summary.total_questions}</strong><span>Questions evaluated</span></div>
                <div><strong>{correctAnswerCount(evaluation.multimodal)}/{evaluation.multimodal.summary.total_questions}</strong><span>Correct answers</span></div>
                <div><strong>{correctSourceCount(evaluation.multimodal)}/{evaluation.multimodal.summary.total_questions}</strong><span>Correct sources</span></div>
                <div><strong>{failedAnswerCount(evaluation.multimodal)}</strong><span>Answer failures</span></div>
                <div><strong>{failedSourceCount(evaluation.multimodal)}</strong><span>Source failures</span></div>
                <div><strong>{evaluation.multimodal.summary.answer_accuracy}%</strong><span>Multimodal accuracy</span></div>
                <div><strong>{evaluation.text_only_baseline.summary.answer_accuracy}%</strong><span>Text-only accuracy</span></div>
                <div><strong>{formatDelta(evaluation.improvement.answer_accuracy_delta)}</strong><span>Improvement</span></div>
                <div><strong>{evaluation.multimodal.summary.source_accuracy}%</strong><span>Multimodal source accuracy</span></div>
                <div><strong>{evaluation.text_only_baseline.summary.source_accuracy}%</strong><span>Text-only source accuracy</span></div>
                <div><strong>{formatDelta(evaluation.improvement.source_accuracy_delta)}</strong><span>Source improvement</span></div>
              </div>
              <div className="category-metrics">
                {Object.entries(evaluation.multimodal.by_content_type || {}).map(([category, metric]) => (
                  <div className="category-metric" key={category}>
                    <strong>{category}</strong>
                    <span>{metric.answer_accuracy}% answers · {metric.source_accuracy}% sources · {metric.total_questions} question(s)</span>
                  </div>
                ))}
              </div>
              <div className="evaluation-results">
                {evaluation.multimodal.results.map((result) => (
                  <div className="evaluation-row" key={result.id}>
                    <span><strong>{result.id}</strong> · {result.question} · Expected: {result.expected_answer}</span>
                    <span>Expected Page {result.expected_page} · {result.answer_match ? "Answer ✓" : "Answer ✕"} · {result.source_match ? "Source ✓" : "Source ✕"}</span>
                    <details className="evaluation-detail">
                      <summary>View generated answer</summary>
                      <p>{result.answer}</p>
                      <p>Actual sources: {result.sources.length ? result.sources.map((page) => `Page ${page}`).join(", ") : "None"}</p>
                    </details>
                  </div>
                ))}
              </div>
            </article>
          )}
          {metrics.length > 0 && (
            <article className="metrics-card" id="performance">
              <p className="section-label">PERFORMANCE</p>
              <div className="metrics-list">
                {metrics.map((metric) => (
                  <div className="metric-row" key={metric.operation}>
                    <span>{metric.operation.replaceAll("_", " ")}</span>
                    <span>{metric.average_ms} ms average · {metric.count} run(s)</span>
                  </div>
                ))}
              </div>
            </article>
          )}
        </section>
      )}
      <section className="workspace-card">
        <div>
          <p className="section-label">YOUR DOCUMENT</p>
          <h2>Upload a PDF to begin</h2>
          <p className="muted">
            The document workspace will show processing status, answers, and
            the exact source page used by the AI.
          </p>
        </div>
        <label className="upload-button">
          {status === "uploading" ? "Uploading..." : "Choose PDF"}
          <input type="file" accept="application/pdf,.pdf" onChange={uploadPdf} disabled={status === "uploading"} />
        </label>
        {message && <p className={`upload-message ${status}`}>{message}</p>}
        {processingStatus && <p className={`processing-status ${status}`}>{processingStatus}</p>}
      </section>
      <section className="history-panel">
        <p className="section-label">DOCUMENT HISTORY</p>
        <h2>Previously uploaded documents</h2>
        <button className="history-toggle" type="button" onClick={() => { setShowArchived(!showArchived); refreshDocuments(!showArchived); }}>
          {showArchived ? "Show active documents" : "Show archived documents"}
        </button>
        <div className="history-controls">
          <input className="history-filter" value={historyFilter} onChange={(event) => setHistoryFilter(event.target.value)} placeholder="Filter documents..." />
          <select className="history-sort" value={historySort} onChange={(event) => setHistorySort(event.target.value)}>
            <option value="newest">Newest first</option><option value="name">Name A–Z</option><option value="favorite">Favorites first</option>
          </select>
        </div>
        {visibleDocuments().length === 0 ? (
          <p className="muted">{documents.length === 0 ? "Uploaded documents will appear here." : "No documents match the current filter."}</p>
        ) : (
          <div className="history-table-wrap">
            <table className="history-table">
              <thead>
                <tr><th>Document</th><th>Size</th><th>Uploaded</th><th>Status</th><th>Tags</th><th>Favorite</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {visibleDocuments().map((document) => (
                  <tr key={document.document_id}>
                    <td><strong>{document.display_name || document.filename}</strong><small>{document.filename}</small></td>
                    <td>{formatFileSize(document.size_bytes)}</td>
                    <td>{formatUploadedAt(document.uploaded_at)}</td>
                    <td><span className={`document-status ${document.archived ? "archived" : ""}`}>{document.archived ? "Archived" : document.status}</span></td>
                    <td><span className="tag-list">{(document.tags || []).join(", ") || "—"}</span></td>
                    <td><button type="button" className="table-action favorite-action" disabled={Boolean(actionInProgress)} onClick={() => toggleFavorite(document)}>{document.favorite ? "★" : "☆"}</button></td>
                    <td className="history-actions">
                      {!document.archived && <button className="table-action" type="button" disabled={Boolean(actionInProgress)} onClick={() => reopenDocument(document)}>{actionInProgress === `open-${document.document_id}` ? "Opening..." : "Open"}</button>}
                      {!document.archived && <button className="table-action" type="button" disabled={Boolean(actionInProgress)} onClick={() => renameDocument(document)}>{actionInProgress === `rename-${document.document_id}` ? "Renaming..." : "Rename"}</button>}
                      {!document.archived && <button className="table-action" type="button" disabled={Boolean(actionInProgress)} onClick={() => editTags(document)}>{actionInProgress === `tags-${document.document_id}` ? "Saving..." : "Tags"}</button>}
                      <a className="table-action" href={`${API_BASE_URL}/api/documents/${document.document_id}/download`} download>PDF</a>
                      {document.archived ? (
                        <><button className="table-action" type="button" disabled={Boolean(actionInProgress)} onClick={() => restoreDocument(document.document_id)}>{actionInProgress === `restore-${document.document_id}` ? "Restoring..." : "Restore"}</button><button className="table-action delete-button" type="button" disabled={Boolean(actionInProgress)} onClick={() => deleteDocument(document.document_id)}>{actionInProgress === `delete-${document.document_id}` ? "Deleting..." : "Delete"}</button></>
                      ) : <button className="table-action archive-button" type="button" disabled={Boolean(actionInProgress)} onClick={() => archiveDocument(document.document_id)}>{actionInProgress === `archive-${document.document_id}` ? "Archiving..." : "Archive"}</button>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
