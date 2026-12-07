from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import get_settings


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
