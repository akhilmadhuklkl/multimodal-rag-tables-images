import { StrictMode, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

function App() {
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [inspection, setInspection] = useState(null);

  async function uploadPdf(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    setStatus("uploading");
    setMessage("");
    setInspection(null);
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
        `http://localhost:8000/api/documents/${result.document_id}/describe-images`,
        { method: "POST" },
      );
      const inspection = await inspectionResponse.json();
      if (!inspectionResponse.ok) {
        throw new Error(inspection.detail || "Document inspection failed.");
      }
      setStatus("success");
      setInspection(inspection);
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
      {inspection && (
        <section className="inspection-panel">
          <div className="inspection-header">
            <div>
              <p className="section-label">DOCUMENT INSPECTION</p>
              <h2>{inspection.filename}</h2>
            </div>
            <div className="stat-chip">{inspection.page_count} pages</div>
          </div>
          <div className="page-list">
            {inspection.pages.map((page) => (
              <article className="page-card" key={page.page_number}>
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
                      src={`http://localhost:8000/media/${inspection.filename.replace(/\.pdf$/i, "")}/images/${image.filename}`}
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
