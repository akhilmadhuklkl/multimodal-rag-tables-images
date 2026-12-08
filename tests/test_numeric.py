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


def test_numeric_hint_looks_up_year_value():
    records = [{"content_type": "table", "content": "| Year | Revenue |\n| --- | --- |\n| 2023 | 150 |\n| 2024 | 180 |"}]

    assert numeric_hint("What was the revenue in 2024?", records) == "Verified calculation: value for 2024 is 180."


def test_numeric_hint_calculates_year_over_year_change():
    records = [{"content_type": "table", "content": "| Year | Revenue |\n| --- | --- |\n| 2023 | 150 |\n| 2024 | 180 |"}]

    assert numeric_hint("How much did revenue increase from 2023 to 2024?", records) == "Verified calculation: change from 2023 to 2024 is 30."
