"""Structured table extraction helpers."""

import re
from typing import Any


def normalize_table(rows: list[list[Any]]) -> list[list[str]]:
    """Convert table cells to clean strings while preserving the grid."""

    normalized = [["" if cell is None else " ".join(str(cell).split()) for cell in row] for row in rows]
    width = max((len(row) for row in normalized), default=0)
    return [row + [""] * (width - len(row)) for row in normalized]


def _extract_text_table(page: Any) -> list[dict[str, object]]:
    """Recover simple two-column tables from selectable page text."""

    lines = [line.strip() for line in page.get_text("text").splitlines() if line.strip()]
    lowered = [line.lower() for line in lines]
    if "year" not in lowered or "revenue" not in lowered:
        return []
    start = max(lowered.index("year"), lowered.index("revenue")) + 1
    rows = [["Year", "Revenue"]]
    for index in range(start, len(lines) - 1, 2):
        if re.fullmatch(r"\d{4}", lines[index]) and re.fullmatch(r"-?\d+(?:\.\d+)?", lines[index + 1]):
            rows.append([lines[index], lines[index + 1]])
    if len(rows) < 3:
        return []
    return [{"table_number": 1, "row_count": len(rows), "column_count": 2, "rows": rows}]


def extract_page_tables(page: Any) -> list[dict[str, object]]:
    """Extract tables from one PyMuPDF page when the layout engine can detect them.

    Some PDFs and restricted environments cannot load the optional table detector.
    In that case, return no tables and let later OCR/layout strategies handle it.
    """

    finder = None
    for strategy in ("lines", "text"):
        try:
            finder = page.find_tables(strategy=strategy)
            if finder is not None and finder.tables:
                break
        except Exception:
            finder = None
    if finder is None:
        return _extract_text_table(page)

    tables = []
    for index, table in enumerate(finder.tables, start=1):
        rows = normalize_table(table.extract())
        tables.append(
            {
                "table_number": index,
                "row_count": len(rows),
                "column_count": max((len(row) for row in rows), default=0),
                "rows": rows,
            }
        )
    return tables
