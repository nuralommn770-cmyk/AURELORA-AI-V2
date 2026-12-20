"""Lightweight pure-Python fuzzy similarity matching for typo-tolerant queries."""

from __future__ import annotations

from difflib import SequenceMatcher
from typing import Dict, List, Optional


class FuzzyMatcher:
    """Matches slightly misspelled or rephrased questions against stored facts."""

    def best_match(self, query: str, candidates: List[Dict[str, object]], threshold: float = 0.62) -> Optional[Dict[str, object]]:
        q = query.strip().lower()
        if not q or not candidates:
            return None
        best_score = 0.0
        best_item: Optional[Dict[str, object]] = None
        for item in candidates:
            target = str(item.get("question", "")).strip().lower()
            if not target:
                continue
            score = SequenceMatcher(None, q, target).ratio()
            if score > best_score:
                best_score = score
                best_item = item
        if best_item and best_score >= threshold:
            res = dict(best_item)
            res["final_confidence"] = round(best_score * 0.85, 3)
            res["epistemic_label"] = "known" if res["final_confidence"] >= 0.70 else "uncertain"
            return res
        return None
