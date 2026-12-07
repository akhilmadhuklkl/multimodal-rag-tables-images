import { StrictMode, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

function App() {
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");

  async function uploadPdf(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    setStatus("uploading");
    setMessage("");
    const formData = new FormData();
    formData.append("file", file);
    try {
      const response = await fetch("http://localhost:8000/api/documents/upload", {
        method: "POST",
        body: formData,
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Upload failed.");
      const inspectionResponse = await fetch(
        `http://localhost:8000/api/documents/${result.document_id}/inspect`,
      );
      const inspection = await inspectionResponse.json();
      if (!inspectionResponse.ok) {
        throw new Error(inspection.detail || "Document inspection failed.");
      }
      setStatus("success");
      setMessage(`${result.filename} uploaded. ${inspection.page_count} page(s) inspected.`);
    } catch (error) {
      setStatus("error");
      setMessage(error.message);
    }
  }

  return (
    <main className="app-shell">
      <section className="hero">
        <p className="eyebrow">PROJECT 11 · DOCUMENT INTELLIGENCE</p>
        <h1>Multimodal RAG</h1>
        <p className="subtitle">
          Ask grounded questions about PDFs, tables, charts, and images.
        </p>
      </section>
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
          <input type="file" accept="application/pdf,.pdf" onChange={uploadPdf} />
        </label>
        {message && <p className={`upload-message ${status}`}>{message}</p>}
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
