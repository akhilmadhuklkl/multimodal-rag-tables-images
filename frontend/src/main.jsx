import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

function App() {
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
        <button type="button">Choose PDF</button>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
