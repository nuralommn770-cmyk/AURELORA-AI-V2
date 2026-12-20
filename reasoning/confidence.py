"""Confidence assessment for reasoning outputs."""

from __future__ import annotations

from typing import Dict


class ConfidenceAssessor:
    """Maps numeric confidence to known/uncertain/unknown status."""

    def assess(self, score: float, source: str = "rule_engine") -> Dict[str, object]:
        clamped = max(0.0, min(1.0, float(score)))
        if clamped >= 0.8:
            status = "known"
        elif clamped >= 0.45:
            status = "uncertain"
        else:
            status = "unknown"
        return {
            "score": round(clamped, 3),
            "status": status,
            "source": source,
        }
