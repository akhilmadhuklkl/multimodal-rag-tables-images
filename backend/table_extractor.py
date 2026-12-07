"""Structured table extraction helpers."""

from typing import Any


def normalize_table(rows: list[list[Any]]) -> list[list[str]]:
    """Convert table cells to clean strings while preserving the grid."""

    return [["" if cell is None else " ".join(str(cell).split()) for cell in row] for row in rows]


def extract_page_tables(page: Any) -> list[dict[str, object]]:
    """Extract tables from one PyMuPDF page when the layout engine can detect them.

    Some PDFs and restricted environments cannot load the optional table detector.
    In that case, return no tables and let later OCR/layout strategies handle it.
    """

    try:
        finder = page.find_tables()
    except Exception:
        return []
    if finder is None:
        return []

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
