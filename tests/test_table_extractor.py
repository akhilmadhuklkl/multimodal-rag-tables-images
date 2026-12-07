import pymupdf

from backend.table_extractor import extract_page_tables, normalize_table


def test_normalize_table_preserves_rows_and_columns():
    rows = [[" Year ", "Revenue\n(in lakh)"], [2023, None]]

    assert normalize_table(rows) == [["Year", "Revenue (in lakh)"], ["2023", ""]]


def test_table_extraction_is_safe_when_detector_is_unavailable():
    document = pymupdf.open()
    page = document.new_page()

    assert extract_page_tables(page) == []

    document.close()


def test_table_extraction_tries_fallback_and_pads_rows():
    class Table:
        def extract(self):
            return [["Header", "Value"], ["A"]]

    class Finder:
        tables = [Table()]

    class Page:
        def __init__(self):
            self.strategies = []

        def find_tables(self, strategy):
            self.strategies.append(strategy)
            return Finder() if strategy == "text" else None

    page = Page()
    result = extract_page_tables(page)

    assert page.strategies == ["lines", "text"]
    assert result[0]["rows"] == [["Header", "Value"], ["A", ""]]
