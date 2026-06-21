from __future__ import annotations

from contextlib import contextmanager
from time import perf_counter
from typing import Iterator

from onevoice_edge_translator.schemas import StageMetric


class LatencyTracker:
    def __init__(self) -> None:
        self.metrics: list[StageMetric] = []

    @contextmanager
    def measure(self, name: str) -> Iterator[None]:
        start = perf_counter()
        try:
            yield
        finally:
            latency_ms = round((perf_counter() - start) * 1000, 2)
            self.metrics.append(StageMetric(name=name, latency_ms=latency_ms))

