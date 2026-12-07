"""Lightweight in-memory timing metrics for local development."""

from contextlib import contextmanager
from time import perf_counter


metrics: list[dict[str, object]] = []


@contextmanager
def measure(operation: str):
    """Record elapsed milliseconds for one safe operation name."""
    started = perf_counter()
    try:
        yield
    finally:
        metrics.append({"operation": operation, "duration_ms": round((perf_counter() - started) * 1000, 2)})


def summarize_metrics() -> list[dict[str, object]]:
    """Return average and count for each measured operation."""
    grouped: dict[str, list[float]] = {}
    for metric in metrics:
        grouped.setdefault(str(metric["operation"]), []).append(float(metric["duration_ms"]))
    return [{"operation": name, "count": len(values), "average_ms": round(sum(values) / len(values), 2)} for name, values in sorted(grouped.items())]
