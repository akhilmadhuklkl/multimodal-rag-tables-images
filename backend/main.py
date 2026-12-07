from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from src.config import get_settings
from backend.uploads import save_pdf


settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")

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
