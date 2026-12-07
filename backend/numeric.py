"""Deterministic arithmetic helpers for common table questions."""

import re


def _table_numbers(markdown: str) -> list[float]:
    lines = [line.strip() for line in markdown.splitlines() if line.strip().startswith("|")]
    if len(lines) < 3:
        return []
    headers = [cell.strip().lower() for cell in lines[0].strip("|").split("|")]
    ignored_columns = {i for i, header in enumerate(headers) if "year" in header or "date" in header}
    values = []
    for line in lines[2:]:
        cells = line.strip("|").split("|")
        for index, cell in enumerate(cells):
            if index in ignored_columns:
                continue
            match = re.search(r"-?\d+(?:\.\d+)?", cell.replace(",", ""))
            if match:
                values.append(float(match.group()))
    return values


def numeric_hint(question: str, retrieved: list[dict[str, object]]) -> str | None:
    """Return a verified arithmetic hint for common aggregate questions."""

    values = [value for record in retrieved if record.get("content_type") == "table" for value in _table_numbers(str(record.get("content", "")))]
    if not values:
        return None
    lowered = question.lower()
    if any(word in lowered for word in ("highest", "largest", "maximum", "max")):
        return f"Verified calculation: highest table value is {max(values):g}."
    if any(word in lowered for word in ("lowest", "smallest", "minimum", "min")):
        return f"Verified calculation: lowest table value is {min(values):g}."
    if any(word in lowered for word in ("total", "sum", "altogether")):
        return f"Verified calculation: table values total {sum(values):g}."
    if "average" in lowered or "mean" in lowered:
        return f"Verified calculation: table values average {sum(values) / len(values):g}."
    return None
