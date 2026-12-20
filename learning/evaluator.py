"""Evaluation engine for measuring intent classification accuracy."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Tuple


class ModelEvaluator:
    """Computes accuracy and per-sample failure diagnostics on labeled data."""

    def evaluate(
        self,
        test_examples: List[Dict[str, Any]],
        predict_fn: Callable[[str], Tuple[str, float]],
    ) -> Dict[str, Any]:
        if not test_examples:
            return {"ok": False, "accuracy": 0.0, "total": 0, "correct": 0, "errors": []}

        correct = 0
        errors: List[Dict[str, Any]] = []
        for ex in test_examples:
            expected = str(ex["intent"]).strip()
            predicted, conf = predict_fn(str(ex["input"]))
            if predicted == expected:
                correct += 1
            else:
                errors.append(
                    {
                        "input": ex["input"],
                        "expected": expected,
                        "predicted": predicted,
                        "confidence": conf,
                    }
                )
        total = len(test_examples)
        return {
            "ok": True,
            "total": total,
            "correct": correct,
            "accuracy": round(correct / total, 4),
            "errors": errors,
        }
