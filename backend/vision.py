"""Optional vision-model descriptions for extracted PDF images."""

import base64
import os
from pathlib import Path


def describe_image(image_path: str | Path) -> dict[str, str]:
    """Describe an image with a vision model when OPENAI_API_KEY is configured."""

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"status": "skipped", "description": "Vision model is not configured."}

    try:
        from openai import OpenAI

        path = Path(image_path)
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        mime_type = "image/jpeg" if path.suffix.lower() in {".jpg", ".jpeg"} else f"image/{path.suffix.lstrip('.')}"
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.getenv("VISION_MODEL", "gpt-4o-mini"),
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Describe this PDF figure or chart, including visible labels and values. Be concise and factual."},
                        {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{encoded}"}},
                    ],
                }
            ],
            max_tokens=300,
        )
        return {"status": "completed", "description": response.choices[0].message.content or "No description returned."}
    except Exception as error:
        return {"status": "failed", "description": f"Vision description failed: {error}"}
