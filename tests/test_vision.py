from backend.vision import describe_image


def test_vision_description_is_skipped_without_api_key(monkeypatch, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    image_path = tmp_path / "figure.png"
    image_path.write_bytes(b"not used")

    result = describe_image(image_path)

    assert result["status"] == "skipped"
