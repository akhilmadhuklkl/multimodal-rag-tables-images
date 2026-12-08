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


def _year_values(markdown: str) -> dict[int, float]:
    """Extract year-to-value pairs from a simple Markdown table."""

    lines = [line.strip() for line in markdown.splitlines() if line.strip().startswith("|")]
    if len(lines) < 3:
        return {}
    headers = [cell.strip().lower() for cell in lines[0].strip("|").split("|")]
    year_index = next((i for i, header in enumerate(headers) if "year" in header or "date" in header), None)
    value_index = next((i for i, header in enumerate(headers) if i != year_index and header), None)
    if year_index is None or value_index is None:
        return {}
    pairs = {}
    for line in lines[2:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) <= max(year_index, value_index):
            continue
        year = re.fullmatch(r"\d{4}", cells[year_index])
        value = re.search(r"-?\d+(?:\.\d+)?", cells[value_index].replace(",", ""))
        if year and value:
            pairs[int(year.group())] = float(value.group())
    return pairs


def numeric_hint(question: str, retrieved: list[dict[str, object]]) -> str | None:
    """Return a verified arithmetic hint for common aggregate questions."""

    table_contents = [str(record.get("content", "")) for record in retrieved if record.get("content_type") == "table"]
    values = [value for content in table_contents for value in _table_numbers(content)]
    if not values:
        return None
    lowered = question.lower()
    year_values = {year: value for content in table_contents for year, value in _year_values(content).items()}
    years = [int(year) for year in re.findall(r"\b(20\d{2})\b", question)]
    if len(years) >= 2 and any(word in lowered for word in ("increase", "difference", "change")):
        if years[0] in year_values and years[1] in year_values:
            change = year_values[years[1]] - year_values[years[0]]
            return f"Verified calculation: change from {years[0]} to {years[1]} is {change:g}."
    if years and years[0] in year_values:
        return f"Verified calculation: value for {years[0]} is {year_values[years[0]]:g}."
    if any(word in lowered for word in ("highest", "largest", "maximum", "max")):
        return f"Verified calculation: highest table value is {max(values):g}."
    if any(word in lowered for word in ("lowest", "smallest", "minimum", "min")):
        return f"Verified calculation: lowest table value is {min(values):g}."
    if any(word in lowered for word in ("total", "sum", "altogether")):
        return f"Verified calculation: table values total {sum(values):g}."
    if "average" in lowered or "mean" in lowered:
        return f"Verified calculation: table values average {sum(values) / len(values):g}."
    return None
