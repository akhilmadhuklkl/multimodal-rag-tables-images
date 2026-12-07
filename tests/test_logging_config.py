import json
import logging

from src.logging_config import JsonFormatter


def test_json_formatter_includes_safe_event_data():
    record = logging.LogRecord("test", logging.INFO, "", 0, "uploaded", (), None)
    record.event_data = {"document_id": "abc", "size_bytes": 10}

    result = json.loads(JsonFormatter().format(record))

    assert result["message"] == "uploaded"
    assert result["size_bytes"] == 10
