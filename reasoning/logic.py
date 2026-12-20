"""Condition evaluation and simple contradiction detection."""

from __future__ import annotations

from typing import Dict, List, Tuple


class LogicEngine:
    """Evaluates basic logical facts and flags direct contradictions."""

    def detect_contradiction(self, statements: List[str]) -> List[Tuple[str, str]]:
        """Detect pairs where one statement asserts 'X is Y' and another 'X is not Y'."""
        assertions: Dict[str, Tuple[bool, str]] = {}
        contradictions: List[Tuple[str, str]] = []

        for raw in statements:
            s = raw.strip().lower().rstrip(".")
            if " is not " in s:
                subj, obj = s.split(" is not ", 1)
                key = f"{subj.strip()}::{obj.strip()}"
                if key in assertions and assertions[key][0] is True:
                    contradictions.append((assertions[key][1], raw))
                assertions[key] = (False, raw)
            elif " is " in s:
                subj, obj = s.split(" is ", 1)
                key = f"{subj.strip()}::{obj.strip()}"
                if key in assertions and assertions[key][0] is False:
                    contradictions.append((assertions[key][1], raw))
                assertions[key] = (True, raw)
        return contradictions

    def evaluate_comparison(self, left: float, op: str, right: float) -> bool:
        if op == ">":
            return left > right
        if op == "<":
            return left < right
        if op in ("=", "=="):
            return left == right
        if op == ">=":
            return left >= right
        if op == "<=":
            return left <= right
        if op == "!=":
            return left != right
        return False
