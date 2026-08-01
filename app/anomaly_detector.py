"""
anomaly_detector.py
Classic statistical anomaly detection over server metric time series.

Uses a rolling z-score: for each new reading, compares it against the
mean/standard deviation of recent history for that server+metric. This
is genuine, explainable ML — no external API required — and is exactly
the kind of lightweight anomaly detection real IT/ops teams run before
reaching for anything heavier.
"""

from __future__ import annotations
import statistics
from collections import defaultdict, deque
from dataclasses import dataclass


@dataclass
class Anomaly:
    server_id: str
    metric: str
    value: float
    z_score: float
    baseline_mean: float
    baseline_stdev: float


class RollingZScoreDetector:
    """
    Keeps a rolling window of recent values per (server_id, metric) and
    flags a new value as anomalous if it's more than `threshold` standard
    deviations from the recent mean.
    """

    def __init__(self, window_size: int = 20, threshold: float = 2.5, min_samples: int = 6):
        self.window_size = window_size
        self.threshold = threshold
        self.min_samples = min_samples
        self._history: dict[tuple[str, str], deque] = defaultdict(
            lambda: deque(maxlen=window_size)
        )

    def observe(self, server_id: str, metric: str, value: float) -> Anomaly | None:
        """
        Feed one new reading in. Returns an Anomaly if it's a statistical
        outlier relative to recent history for that server+metric,
        otherwise returns None and just records the value.
        """
        key = (server_id, metric)
        history = self._history[key]

        anomaly = None
        if len(history) >= self.min_samples:
            mean = statistics.mean(history)
            stdev = statistics.pstdev(history) or 1e-6  # avoid divide-by-zero on flat data
            z = (value - mean) / stdev
            if abs(z) >= self.threshold:
                anomaly = Anomaly(
                    server_id=server_id,
                    metric=metric,
                    value=value,
                    z_score=round(z, 2),
                    baseline_mean=round(mean, 2),
                    baseline_stdev=round(stdev, 2),
                )

        history.append(value)
        return anomaly
