"""Run the 20-question benchmark against the generated demo PDF."""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
from fastapi.testclient import TestClient

from backend.main import app, indexes


def main() -> None:
    load_dotenv()
    demo_path = Path("data/demo/multimodal_demo_report.pdf")
    if not demo_path.exists():
        raise SystemExit("Demo PDF not found. Run: python scripts/create_demo_pdf.py")

    client = TestClient(app)
    upload = client.post(
        "/api/documents/upload",
        files={"file": (demo_path.name, demo_path.read_bytes(), "application/pdf")},
    )
    upload.raise_for_status()
    document_id = upload.json()["document_id"]
    try:
        described = client.post(f"/api/documents/{document_id}/describe-images")
        described.raise_for_status()
        indexed = client.post(f"/api/documents/{document_id}/index")
        indexed.raise_for_status()
        report = client.post(f"/api/documents/{document_id}/evaluate")
        report.raise_for_status()
        data = report.json()
        print(json.dumps({
            "multimodal": data["multimodal"]["summary"],
            "text_only_baseline": data["text_only_baseline"]["summary"],
            "improvement": data["improvement"],
            "multimodal_by_content_type": data["multimodal"]["by_content_type"],
        }, indent=2))
    finally:
        indexes.pop(document_id, None)
        Path(upload.json()["path"]).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
