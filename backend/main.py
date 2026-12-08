from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from src.config import get_settings
from backend.pdf_parser import inspect_pdf
from backend.uploads import save_pdf
from backend.vision import describe_image
from backend.records import build_records
from backend.vector_index import VectorIndex
from backend.answer import generate_answer
from backend.evaluation import run_evaluation
from backend.evaluation import compare_summaries
from backend.baseline import text_only_records
from src.logging_config import configure_logging
from src.metrics import measure, summarize_metrics
from backend.document_store import archive_document, delete_document, load_documents, rename_document, restore_document, save_document, set_favorite, set_tags
from backend.security import validate_document_id
import shutil
import json
import logging
import uuid
import hashlib
from datetime import datetime, timezone
from pathlib import Path


settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger("multimodal_rag.api")
indexes: dict[str, VectorIndex] = {}
document_status: dict[str, dict[str, str]] = {}


def set_document_status(document_id: str, status: str, message: str = "") -> None:
    document_status[document_id] = {"status": status, "message": message}
    for document in load_documents(settings.document_registry_path):
        if document["document_id"] == document_id:
            document.update(document_status[document_id])
            save_document(settings.document_registry_path, document)
            break


def processing_error(document_id: str, error: Exception) -> HTTPException:
    message = f"Processing failed: {error}"
    set_document_status(document_id, "failed", message)
    return HTTPException(status_code=500, detail=message)


def safe_document_id(document_id: str) -> str:
    try:
        return validate_document_id(document_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail="Invalid document ID.") from error


def index_path(document_id: str) -> Path:
    return Path(settings.vector_store_path) / f"{safe_document_id(document_id)}.pkl"


def document_pdf_path(document_id: str) -> Path:
    return Path(settings.upload_directory) / f"{safe_document_id(document_id)}.pdf"


def get_index(document_id: str) -> VectorIndex | None:
    document_id = safe_document_id(document_id)
    if document_id in indexes:
        return indexes[document_id]
    path = index_path(document_id)
    if not path.exists():
        return None
    indexes[document_id] = VectorIndex.load(path)
    return indexes[document_id]
app = FastAPI(title=settings.app_name, version="0.1.0")
app.mount("/media", StaticFiles(directory=settings.media_directory, check_dir=False), name="media")


@app.middleware("http")
async def add_request_id(request, call_next):
    """Attach a non-sensitive request ID to every API response."""

    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info("request_completed", extra={"event_data": {"request_id": request_id, "method": request.method, "path": request.url.path, "status_code": response.status_code}})
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, object]:
    """Confirm that the backend is running."""

    return {"status": "ok", "service": "multimodal-rag-api", "loaded_indexes": len(indexes)}


@app.get("/api/documents")
def list_documents(include_archived: bool = False) -> dict[str, object]:
    """List uploaded document metadata from the local registry."""
    documents = load_documents(settings.document_registry_path)
    if not include_archived:
        documents = [document for document in documents if not document.get("archived", False)]
    return {"documents": documents}


@app.post("/api/documents/{document_id}/archive")
def archive_document_endpoint(document_id: str) -> dict[str, str]:
    """Archive a document without deleting its PDF or index."""
    if not archive_document(settings.document_registry_path, document_id):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"document_id": document_id, "status": "archived"}


@app.post("/api/documents/{document_id}/restore")
def restore_document_endpoint(document_id: str) -> dict[str, str]:
    """Restore an archived document to the normal history list."""
    if not restore_document(settings.document_registry_path, document_id):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"document_id": document_id, "status": "restored"}


@app.post("/api/documents/{document_id}/rename")
def rename_document_endpoint(document_id: str, name: str = Query(..., min_length=1, max_length=120)) -> dict[str, str]:
    """Rename a document's display label without moving its files."""

    if not name.strip():
        raise HTTPException(status_code=422, detail="Document name must contain non-whitespace characters.")
    if not rename_document(settings.document_registry_path, document_id, name.strip()):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"document_id": document_id, "display_name": name.strip(), "status": "renamed"}


@app.post("/api/documents/{document_id}/favorite")
def favorite_document_endpoint(document_id: str, favorite: bool = Query(...)) -> dict[str, object]:
    """Set or clear a document's favorite marker."""

    if not set_favorite(settings.document_registry_path, document_id, favorite):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"document_id": document_id, "favorite": favorite, "status": "updated"}


@app.post("/api/documents/{document_id}/tags")
def tag_document_endpoint(document_id: str, tags: str = Query("", max_length=300)) -> dict[str, object]:
    """Replace document tags from a comma-separated query value."""

    normalized = sorted({tag.strip() for tag in tags.split(",") if tag.strip()})
    if not set_tags(settings.document_registry_path, document_id, normalized):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"document_id": document_id, "tags": normalized, "status": "updated"}


@app.delete("/api/documents/{document_id}")
def delete_document_endpoint(document_id: str) -> dict[str, str]:
    """Permanently delete an archived document and its local artifacts."""
    documents = load_documents(settings.document_registry_path)
    document = next((item for item in documents if item["document_id"] == document_id), None)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    if not document.get("archived", False):
        raise HTTPException(status_code=409, detail="Archive the document before deleting it.")
    delete_document(settings.document_registry_path, document_id)
    document_pdf_path(document_id).unlink(missing_ok=True)
    shutil.rmtree(Path(settings.media_directory) / safe_document_id(document_id), ignore_errors=True)
    index_path(document_id).unlink(missing_ok=True)
    indexes.pop(document_id, None)
    document_status.pop(document_id, None)
    return {"document_id": document_id, "status": "deleted"}


@app.get("/api/documents/{document_id}/workspace")
def restore_document_workspace(document_id: str) -> dict[str, object]:
    """Reload inspection data and restore the saved index for a document."""
    index = get_index(document_id)
    if index is None:
        raise HTTPException(status_code=409, detail="No saved index exists for this document.")
    inspection = inspect_document(document_id)
    return {"document_id": document_id, "inspection": inspection, "status": "ready"}


@app.get("/api/documents/{document_id}/download")
def download_document(document_id: str):
    """Download the original uploaded PDF for a document."""

    pdf_path = document_pdf_path(document_id)
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="Document not found.")
    return FileResponse(pdf_path, media_type="application/pdf", filename=pdf_path.name)


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)) -> dict[str, str | int]:
    """Receive one PDF and store it for the document-processing pipeline."""

    try:
        content = await file.read()
        checksum = hashlib.sha256(content).hexdigest()
        for existing in load_documents(settings.document_registry_path):
            if existing.get("sha256") == checksum:
                return {**existing, "duplicate": True, "processing_status": existing.get("status", "uploaded")}
        result = save_pdf(settings.upload_directory, file.filename or "document.pdf", content)
        result["uploaded_at"] = datetime.now(timezone.utc).isoformat()
        set_document_status(result["document_id"], "uploaded", "PDF uploaded successfully.")
        save_document(settings.document_registry_path, {"document_id": result["document_id"], "filename": result["filename"], "size_bytes": result["size_bytes"], "status": "uploaded", "message": "PDF uploaded successfully."})
        logger.info("document_uploaded", extra={"event_data": {"document_id": result["document_id"], "size_bytes": result["size_bytes"]}})
        return {**result, "processing_status": "uploaded"}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/api/documents/{document_id}/inspect")
def inspect_document(document_id: str) -> dict[str, object]:
    """Inspect an uploaded document and return page-level text."""

    pdf_path = document_pdf_path(document_id)
    try:
        with measure("pdf_inspection"):
            result = inspect_pdf(pdf_path, settings.media_directory)
        set_document_status(document_id, "inspected", "PDF pages inspected.")
        logger.info("document_inspected", extra={"event_data": {"document_id": document_id, "page_count": result["page_count"]}})
        return result
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Document not found.") from error
    except Exception as error:
        logger.exception("document_processing_failed", extra={"event_data": {"document_id": document_id}})
        raise processing_error(document_id, error) from error


@app.post("/api/documents/{document_id}/describe-images")
def describe_document_images(document_id: str) -> dict[str, object]:
    """Generate optional vision descriptions for the document's extracted images."""

    pdf_path = document_pdf_path(document_id)
    try:
        inspection = inspect_pdf(pdf_path, settings.media_directory)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Document not found.") from error
    except Exception as error:
        raise processing_error(document_id, error) from error

    for page in inspection["pages"]:
        for image in page["images"]:
            image_path = f"{settings.media_directory}/{document_id}/images/{image['filename']}"
            image.update(describe_image(image_path))
    set_document_status(document_id, "described", "Images and charts analyzed.")
    logger.info("images_described", extra={"event_data": {"document_id": document_id}})
    return inspection


@app.get("/api/documents/{document_id}/records")
def get_document_records(document_id: str) -> dict[str, object]:
    """Return unified records ready for embedding and retrieval."""

    pdf_path = document_pdf_path(document_id)
    try:
        inspection = inspect_pdf(pdf_path, settings.media_directory)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Document not found.") from error
    except Exception as error:
        raise processing_error(document_id, error) from error
    records = build_records(inspection)
    return {"filename": inspection["filename"], "record_count": len(records), "records": records}


@app.post("/api/documents/{document_id}/index")
def index_document(document_id: str) -> dict[str, object]:
    """Build a local vector index for one uploaded document."""

    try:
        with measure("indexing"):
            records_response = get_document_records(document_id)
            indexes[document_id] = VectorIndex.build(records_response["records"])
            indexes[document_id].save(index_path(document_id))
    except Exception as error:
        raise processing_error(document_id, error) from error
    set_document_status(document_id, "ready", "Document is ready for questions.")
    logger.info("document_indexed", extra={"event_data": {"document_id": document_id, "record_count": records_response["record_count"]}})
    return {"document_id": document_id, "record_count": records_response["record_count"], "status": "indexed"}


@app.get("/api/documents/{document_id}/status")
def get_document_status(document_id: str) -> dict[str, str]:
    """Return the latest processing status for a document."""

    if not document_pdf_path(document_id).exists():
        raise HTTPException(status_code=404, detail="Document not found.")
    return document_status.get(document_id, {"status": "uploaded", "message": "PDF uploaded successfully."})


@app.get("/api/metrics")
def get_metrics() -> dict[str, object]:
    """Return aggregate processing-time metrics."""
    return {"metrics": summarize_metrics()}


@app.get("/api/documents/{document_id}/search")
def search_document(document_id: str, q: str = Query(..., min_length=1, max_length=500), limit: int = Query(5, ge=1, le=20)) -> dict[str, object]:
    """Search indexed document records by meaning and return provenance."""

    if not q.strip():
        raise HTTPException(status_code=422, detail="Question must contain non-whitespace characters.")
    q = q.strip()
    index = get_index(document_id)
    if index is None:
        raise HTTPException(status_code=409, detail="Document is not indexed yet.")
    with measure("search"):
        results = index.search(q, min(max(limit, 1), 20))
    return {"query": q, "results": results}


@app.post("/api/documents/{document_id}/ask")
def ask_document(document_id: str, q: str = Query(..., min_length=1, max_length=500), limit: int = Query(5, ge=1, le=20)) -> dict[str, object]:
    """Retrieve evidence and generate a grounded answer."""

    if not q.strip():
        raise HTTPException(status_code=422, detail="Question must contain non-whitespace characters.")
    q = q.strip()
    index = get_index(document_id)
    if index is None:
        raise HTTPException(status_code=409, detail="Document is not indexed yet.")
    with measure("question_answering"):
        retrieved = index.search(q, min(max(limit, 1), 8))
        answer = generate_answer(q, retrieved)
    return {"query": q, "retrieved": retrieved, **answer}


@app.post("/api/documents/{document_id}/evaluate")
def evaluate_document(document_id: str) -> dict[str, object]:
    """Run the starter benchmark against an indexed document."""

    index = get_index(document_id)
    if index is None:
        raise HTTPException(status_code=409, detail="Document is not indexed yet.")
    questions_path = Path(__file__).parent.parent / "evaluation" / "questions.json"
    questions = json.loads(questions_path.read_text(encoding="utf-8"))
    records = index.records
    multimodal_report = run_evaluation(index, questions, generate_answer)
    baseline_report = run_evaluation(VectorIndex.build(text_only_records(records)), questions, generate_answer)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "multimodal": multimodal_report,
        "text_only_baseline": baseline_report,
        "improvement": compare_summaries(multimodal_report["summary"], baseline_report["summary"]),
    }
