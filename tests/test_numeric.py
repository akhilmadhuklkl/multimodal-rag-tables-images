from backend.numeric import numeric_hint


def test_numeric_hint_calculates_highest_value_without_year_column():
    records = [{
        "content_type": "table",
        "content": "| Year | Revenue |\n| --- | --- |\n| 2023 | 120 |\n| 2024 | 180 |",
    }]

    assert numeric_hint("Which year had the highest revenue?", records) == "Verified calculation: highest table value is 180."


def test_numeric_hint_calculates_total():
    records = [{"content_type": "table", "content": "| Item | Sales |\n| --- | --- |\n| A | 10 |\n| B | 20 |"}]

    assert numeric_hint("What is the total sales?", records) == "Verified calculation: table values total 30."
