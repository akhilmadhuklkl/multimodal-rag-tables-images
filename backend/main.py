from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.config import get_settings
from backend.pdf_parser import inspect_pdf
from backend.uploads import save_pdf
from backend.vision import describe_image
from backend.records import build_records


settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
app.mount("/media", StaticFiles(directory=settings.media_directory, check_dir=False), name="media")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """Confirm that the backend is running."""

    return {"status": "ok", "service": "multimodal-rag-api"}


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)) -> dict[str, str | int]:
    """Receive one PDF and store it for the document-processing pipeline."""

    try:
        content = await file.read()
        return save_pdf(settings.upload_directory, file.filename or "document.pdf", content)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/api/documents/{document_id}/inspect")
def inspect_document(document_id: str) -> dict[str, object]:
    """Inspect an uploaded document and return page-level text."""

    pdf_path = f"{settings.upload_directory}/{document_id}.pdf"
    try:
        return inspect_pdf(pdf_path, settings.media_directory)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Document not found.") from error


@app.post("/api/documents/{document_id}/describe-images")
def describe_document_images(document_id: str) -> dict[str, object]:
    """Generate optional vision descriptions for the document's extracted images."""

    pdf_path = f"{settings.upload_directory}/{document_id}.pdf"
    try:
        inspection = inspect_pdf(pdf_path, settings.media_directory)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Document not found.") from error

    for page in inspection["pages"]:
        for image in page["images"]:
            image_path = f"{settings.media_directory}/{document_id}/images/{image['filename']}"
            image.update(describe_image(image_path))
    return inspection


@app.get("/api/documents/{document_id}/records")
def get_document_records(document_id: str) -> dict[str, object]:
    """Return unified records ready for embedding and retrieval."""

    pdf_path = f"{settings.upload_directory}/{document_id}.pdf"
    try:
        inspection = inspect_pdf(pdf_path, settings.media_directory)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Document not found.") from error
    records = build_records(inspection)
    return {"filename": inspection["filename"], "record_count": len(records), "records": records}
