from src.config import Settings, get_settings


def test_default_settings_are_safe_for_local_development():
    settings = get_settings()

    assert isinstance(settings, Settings)
    assert settings.app_name == "Multimodal RAG for Tables and Images"
    assert settings.vector_store_path == "chroma_db"
