"""Source verification and confidence labeling for knowledge facts."""

from __future__ import annotations

from typing import Dict


class KnowledgeVerifier:
    """Labels fact certainty so AURELORA distinguishes known, uncertain, and unknown."""

    _STATUS_SCORES: Dict[str, float] = {
        "verified": 0.92,
        "reviewed": 0.80,
        "user_supplied": 0.60,
        "unverified": 0.40,
    }

    def assess_confidence(self, verification_status: str, match_score: float) -> float:
        base = self._STATUS_SCORES.get(verification_status, 0.5)
        return round(min(0.99, base * match_score), 3)

    def label(self, confidence: float) -> str:
        if confidence >= 0.70:
            return "known"
        if confidence >= 0.45:
            return "uncertain"
        return "unknown"
