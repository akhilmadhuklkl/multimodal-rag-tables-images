"""Optional vision-model descriptions for extracted PDF images."""

import base64
import os
from pathlib import Path

VISION_PROMPT = (
    "Analyze this PDF figure or chart for retrieval. Return a concise factual description. "
    "If it is a chart, include its title, chart type, trend, visible axis labels, "
    "and exact visible values with their labels. If it is another figure, describe "
    "the subject and any visible text. Do not guess information that is not visible."
)


def describe_image(image_path: str | Path) -> dict[str, str]:
    """Describe an image with Gemini when GEMINI_API_KEY is configured."""

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"status": "skipped", "description": "Gemini vision model is not configured."}

    try:
        from google import genai
        from google.genai import types

        path = Path(image_path)
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        mime_type = "image/jpeg" if path.suffix.lower() in {".jpg", ".jpeg"} else f"image/{path.suffix.lstrip('.') }"
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=os.getenv("VISION_MODEL", "gemini-3.5-flash-lite"),
            contents=[
                VISION_PROMPT,
                types.Part.from_bytes(data=base64.b64decode(encoded), mime_type=mime_type),
            ],
        )
        return {"status": "completed", "description": response.text or "No description returned."}
    except Exception as error:
        return {"status": "failed", "description": f"Vision description failed: {error}"}
