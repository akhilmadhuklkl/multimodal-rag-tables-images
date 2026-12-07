from src.metrics import measure, metrics, summarize_metrics


def test_metrics_record_and_summarize_operation():
    metrics.clear()
    with measure("test_operation"):
        pass

    result = summarize_metrics()

    assert result[0]["operation"] == "test_operation"
    assert result[0]["count"] == 1
