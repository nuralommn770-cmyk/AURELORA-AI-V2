"""Basic descriptive statistics helpers."""

from __future__ import annotations

import math
from typing import Any, Dict, List


class StatisticsEngine:
    """Computes mean, median, variance, standard deviation, min, and max."""

    def summary(self, values: List[float]) -> Dict[str, Any]:
        if not values:
            return {"ok": False, "error": "Empty dataset."}
        n = len(values)
        mean = sum(values) / n
        sorted_vals = sorted(values)
        mid = n // 2
        median = (
            (sorted_vals[mid - 1] + sorted_vals[mid]) / 2.0
            if n % 2 == 0
            else sorted_vals[mid]
        )
        variance = sum((x - mean) ** 2 for x in values) / n
        std_dev = math.sqrt(variance)
        return {
            "ok": True,
            "count": n,
            "sum": round(sum(values), 6),
            "mean": round(mean, 6),
            "median": round(median, 6),
            "min": min(values),
            "max": max(values),
            "variance": round(variance, 6),
            "std_dev": round(std_dev, 6),
        }
