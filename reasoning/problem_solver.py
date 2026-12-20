"""Multi-step logical and mathematical problem solver (linear + quadratic + word problems)."""

from __future__ import annotations

import re
from typing import Any, Dict

from mathematics.algebra import AlgebraEngine
from mathematics.arithmetic import ArithmeticEngine
from mathematics.geometry import GeometryEngine
from mathematics.statistics import StatisticsEngine
from reasoning.confidence import ConfidenceAssessor
from reasoning.logic import LogicEngine


class ProblemSolver:
    """Parses word problems, arithmetic, linear equations, and quadratic equations."""

    _ASSIGN_RE = re.compile(r"\b([A-Za-z])\s*=\s*(-?\d+(?:\.\d+)?)\b")
    _TARGET_RE = re.compile(
        r"(?:calculate|find|compute|evaluate|what is|হিসাব করো|মান কত|计算|求)\s*([A-Za-z0-9+\-*/().\s^]+)",
        re.IGNORECASE,
    )
    _PERCENT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*%\s*(?:of|এর)\s*(\d+(?:\.\d+)?)", re.IGNORECASE)
    _UNIT_RE = re.compile(
        r"convert\s+(-?\d+(?:\.\d+)?)\s*([a-zA-Z]+)\s+to\s+([a-zA-Z]+)", re.IGNORECASE
    )

    def __init__(self) -> None:
        self.arithmetic = ArithmeticEngine()
        self.algebra = AlgebraEngine()
        self.statistics = StatisticsEngine()
        self.geometry = GeometryEngine()
        self.logic = LogicEngine()
        self.confidence = ConfidenceAssessor()

    def solve(self, text: str) -> Dict[str, Any]:
        # 1. Variable assignment + expression word problem
        assigns = {
            var: (float(val) if "." in val else int(val))
            for var, val in self._ASSIGN_RE.findall(text)
        }
        if assigns:
            target_match = self._TARGET_RE.search(text)
            expr = target_match.group(1).strip(" ?.।") if target_match else ""
            if not expr and "," in text:
                expr = text.split(",")[-1].strip(" ?.।")
            if expr and any(op in expr for op in "+-*/^"):
                eval_res = self.algebra.evaluate_with_vars(expr, assigns)
                if eval_res["ok"]:
                    return {
                        "ok": True,
                        "method": "variable_substitution",
                        "result": eval_res["result"],
                        "steps": [
                            f"Assigned variables: {assigns}",
                            f"Expression: {expr}",
                            f"Substituted: {eval_res['substituted']}",
                            f"Result: {eval_res['result']}",
                        ],
                        "confidence": self.confidence.assess(0.98, "reasoning_algebra"),
                    }

        # 2. Percentage word problem
        pct_match = self._PERCENT_RE.search(text)
        if pct_match:
            p, total = float(pct_match.group(1)), float(pct_match.group(2))
            val = self.arithmetic.percentage(p, total)
            return {
                "ok": True,
                "method": "percentage",
                "result": val,
                "steps": [f"({p:g} / 100) × {total:g} = {val:g}"],
                "confidence": self.confidence.assess(0.98, "mathematics_percentage"),
            }

        # 3. Unit conversion
        unit_match = self._UNIT_RE.search(text)
        if unit_match:
            val, fu, tu = float(unit_match.group(1)), unit_match.group(2), unit_match.group(3)
            conv = self.geometry.convert_unit(val, fu, tu)
            if conv["ok"]:
                return {
                    "ok": True,
                    "method": "unit_conversion",
                    "result": f"{conv['result']} {tu}",
                    "steps": [f"{val:g} {fu} = {conv['result']} {tu}"],
                    "confidence": self.confidence.assess(0.98, "mathematics_geometry"),
                }

        # 4. Quadratic equation like "solve x^2 - 5x + 6 = 0"
        if ("^2" in text or "²" in text) and "=" in text:
            cleaned_q = re.sub(r"^(?:solve|সমাধান\s*করো|解方程)\s*:?\s*", "", text, flags=re.IGNORECASE).strip(" ?.।")
            quad = self.algebra.solve_quadratic(cleaned_q)
            if quad["ok"]:
                return {
                    "ok": True,
                    "method": "quadratic_equation",
                    "result": f"roots = {quad['roots']}",
                    "steps": quad["steps"],
                    "confidence": self.confidence.assess(0.98, "mathematics_quadratic"),
                }

        # 5. Linear equation like "solve 2x + 4 = 10"
        if "=" in text and re.search(r"[A-Za-z]", text):
            cleaned_eq = re.sub(r"^(?:solve|সমাধান\s*করো|解方程)\s*:?\s*", "", text, flags=re.IGNORECASE).strip(" ?.।")
            lin = self.algebra.solve_linear(cleaned_eq)
            if lin["ok"]:
                return {
                    "ok": True,
                    "method": "linear_equation",
                    "result": f"{lin['variable']} = {lin['solution']}",
                    "steps": lin["steps"],
                    "confidence": self.confidence.assess(0.97, "mathematics_algebra"),
                }

        # 6. Direct arithmetic expression inside text
        expr_clean = re.sub(
            r"^(?:calculate|compute|what is|হিসাব\s*করো|মান\s*কত|计算)\s*:?\s*",
            "",
            text.strip(),
            flags=re.IGNORECASE,
        ).strip(" ?.।")
        if re.fullmatch(r"[\d.\s+\-*/()^%×÷]+", expr_clean) and any(op in expr_clean for op in "+-*/^%×÷"):
            arith = self.arithmetic.evaluate(expr_clean)
            if arith["ok"]:
                return {
                    "ok": True,
                    "method": "arithmetic",
                    "result": arith["result"],
                    "steps": [f"{expr_clean} = {arith['result']}"],
                    "confidence": self.confidence.assess(0.99, "mathematics_arithmetic"),
                }

        # 7. Contradiction check if multiple sentences given
        if ";" in text or "." in text:
            parts = [p.strip() for p in re.split(r"[;.]", text) if p.strip()]
            contradictions = self.logic.detect_contradiction(parts)
            if contradictions:
                return {
                    "ok": True,
                    "method": "contradiction_detection",
                    "result": f"Contradiction detected between: '{contradictions[0][0]}' and '{contradictions[0][1]}'",
                    "steps": [f"Compared {len(parts)} statements."],
                    "confidence": self.confidence.assess(0.90, "reasoning_logic"),
                }

        return {
            "ok": False,
            "error": "Could not solve this problem with current offline rules.",
            "confidence": self.confidence.assess(0.2, "reasoning_fallback"),
        }
