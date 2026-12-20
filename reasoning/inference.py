"""Rule-based forward-chaining inference engine."""

from __future__ import annotations

from typing import Dict, List, Set, Tuple


class InferenceEngine:
    """Applies simple IF->THEN rules to derive conclusions transparently."""

    def __init__(self) -> None:
        self.rules: List[Tuple[Set[str], str]] = [
            ({"rain", "outdoor"}, "carry_umbrella"),
            ({"battery_low", "offline"}, "save_work_now"),
            ({"ram_high"}, "reduce_cache"),
        ]

    def add_rule(self, premises: List[str], conclusion: str) -> None:
        self.rules.append(({p.strip().lower() for p in premises}, conclusion.strip()))

    def infer(self, known_facts: List[str]) -> Dict[str, List[str]]:
        facts = {f.strip().lower() for f in known_facts}
        derived: List[str] = []
        changed = True
        while changed:
            changed = False
            for premises, conclusion in self.rules:
                if premises.issubset(facts) and conclusion.lower() not in facts:
                    facts.add(conclusion.lower())
                    derived.append(conclusion)
                    changed = True
        return {"derived": derived, "all_facts": sorted(facts)}
