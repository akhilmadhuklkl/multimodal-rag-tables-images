"""Create a small, reproducible PDF for local end-to-end testing."""

from io import BytesIO
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw


OUTPUT = Path("data/demo/multimodal_demo_report.pdf")


def chart_bytes() -> bytes:
    image = Image.new("RGB", (900, 500), "white")
    draw = ImageDraw.Draw(image)
    values = [100, 120, 150, 180]
    labels = ["2021", "2022", "2023", "2024"]
    draw.text((40, 25), "Revenue Growth", fill="black")
    for index, value in enumerate(values):
        x = 100 + index * 190
        height = value * 2
        draw.rectangle((x, 430 - height, x + 90, 430), fill="#5264d8")
        draw.text((x + 18, 445), labels[index], fill="black")
        draw.text((x + 25, 410 - height), str(value), fill="black")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def scanned_page_bytes() -> bytes:
    image = Image.new("RGB", (900, 600), "white")
    draw = ImageDraw.Draw(image)
    draw.text((60, 80), "Annual Performance", fill="black")
    draw.text((60, 140), "Scanned page for OCR testing", fill="black")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def create_demo_pdf(output: Path = OUTPUT) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open()

    page = document.new_page()
    page.insert_text((72, 72), "Multimodal RAG Demo Report")
    page.insert_text((72, 110), "This document is used to test text, tables, charts, images, and OCR.")

    page = document.new_page()
    page.insert_text((72, 72), "Revenue Table")
    rows = [("Year", "Revenue"), ("2021", "100"), ("2022", "120"), ("2023", "150"), ("2024", "180")]
    for row_index, row in enumerate(rows):
        y = 120 + row_index * 28
        page.insert_text((90, y), row[0])
        page.insert_text((230, y), row[1])
        page.draw_line((70, y + 8), (320, y + 8))

    page = document.new_page()
    page.insert_text((72, 72), "Revenue chart: revenue increased each year.")
    page.insert_image((72, 110, 520, 400), stream=chart_bytes())

    page = document.new_page()
    page.insert_image((72, 72, 520, 420), stream=scanned_page_bytes())

    document.save(output)
    document.close()
    return output


if __name__ == "__main__":
    print(create_demo_pdf())
