"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Safe runtime settings for local development."""

    app_name: str = "Multimodal RAG for Tables and Images"
    log_level: str = "INFO"
    vector_store_path: str = "chroma_db"
    upload_directory: str = "data/raw"
    media_directory: str = "data/processed"
    vision_model: str = "gemini-3.5-flash-lite"
    document_registry_path: str = "data/processed/documents.json"
    embedding_provider: str = "hybrid"
    semantic_model: str = "all-MiniLM-L6-v2"
    cors_origins: str = "http://localhost:5173"


def get_settings() -> Settings:
    """Return settings without exposing or storing secret values."""

    return Settings(
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        vector_store_path=os.getenv("VECTOR_STORE_PATH", "chroma_db"),
        upload_directory=os.getenv("UPLOAD_DIRECTORY", "data/raw"),
        media_directory=os.getenv("MEDIA_DIRECTORY", "data/processed"),
        vision_model=os.getenv("VISION_MODEL", "gemini-3.5-flash-lite"),
        document_registry_path=os.getenv("DOCUMENT_REGISTRY_PATH", "data/processed/documents.json"),
        embedding_provider=os.getenv("EMBEDDING_PROVIDER", "hybrid"),
        semantic_model=os.getenv("SEMANTIC_MODEL", "all-MiniLM-L6-v2"),
        cors_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173"),
    )
