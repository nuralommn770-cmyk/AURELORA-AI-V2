"""Linear and quadratic algebra solver plus variable substitution."""

from __future__ import annotations

import math
import re
from typing import Any, Dict

from mathematics.arithmetic import ArithmeticEngine


class AlgebraEngine:
    """Solves linear (ax + b = c) and quadratic (ax^2 + bx + c = 0) equations."""

    def __init__(self) -> None:
        self.arithmetic = ArithmeticEngine()

    def solve_linear(self, equation: str) -> Dict[str, Any]:
        """Solve simple single-variable linear equations like '2x + 4 = 10'."""
        eq = equation.replace(" ", "").replace("−", "-")
        match = re.fullmatch(r"([+-]?\d*(?:\.\d+)?)([A-Za-z])([+-]\d+(?:\.\d+)?)?=([+-]?\d+(?:\.\d+)?)", eq)
        if not match:
            return {"ok": False, "error": "Unsupported equation format. Try: 2x + 4 = 10"}
        a_str, var, b_str, c_str = match.groups()
        a = 1.0 if a_str in ("", "+") else (-1.0 if a_str == "-" else float(a_str))
        b = float(b_str) if b_str else 0.0
        c = float(c_str)
        if a == 0:
            return {"ok": False, "error": "Coefficient of variable cannot be zero."}
        sol = (c - b) / a
        sol = int(sol) if sol.is_integer() else round(sol, 6)
        return {
            "ok": True,
            "variable": var,
            "solution": sol,
            "steps": [
                f"{a:g}{var} + ({b:g}) = {c:g}",
                f"{a:g}{var} = {c - b:g}",
                f"{var} = ({c - b:g}) / {a:g} = {sol}",
            ],
        }

    def solve_quadratic(self, equation: str) -> Dict[str, Any]:
        """Solve quadratic equations of form 'ax^2 + bx + c = 0'."""
        eq = equation.replace(" ", "").replace("−", "-").replace("²", "^2")
        m = re.fullmatch(
            r"([+-]?\d*(?:\.\d+)?)([A-Za-z])\^2([+-]\d*(?:\.\d+)?[A-Za-z])?([+-]\d+(?:\.\d+)?)?=0",
            eq,
        )
        if not m:
            return {"ok": False, "error": "Unsupported quadratic format. Try: x^2 - 5x + 6 = 0"}
        a_str, var, b_term, c_str = m.groups()
        a = 1.0 if a_str in ("", "+") else (-1.0 if a_str == "-" else float(a_str))
        if a == 0:
            return {"ok": False, "error": "Leading coefficient 'a' cannot be zero."}

        b = 0.0
        if b_term:
            coef = b_term[:-1]
            b = 1.0 if coef in ("", "+") else (-1.0 if coef == "-" else float(coef))
        c = float(c_str) if c_str else 0.0

        disc = b * b - 4 * a * c
        steps = [f"Identified a={a:g}, b={b:g}, c={c:g}", f"Discriminant D = b^2 - 4ac = {disc:g}"]
        if disc > 0:
            sqrt_d = math.sqrt(disc)
            r1 = (-b + sqrt_d) / (2 * a)
            r2 = (-b - sqrt_d) / (2 * a)
            r1_fmt = int(r1) if r1.is_integer() else round(r1, 6)
            r2_fmt = int(r2) if r2.is_integer() else round(r2, 6)
            steps.append(f"Two real roots: {var}1 = {r1_fmt}, {var}2 = {r2_fmt}")
            return {"ok": True, "roots": [r1_fmt, r2_fmt], "discriminant": round(disc, 6), "steps": steps}
        if disc == 0:
            r = -b / (2 * a)
            r_fmt = int(r) if r.is_integer() else round(r, 6)
            steps.append(f"One repeated real root: {var} = {r_fmt}")
            return {"ok": True, "roots": [r_fmt], "discriminant": 0, "steps": steps}
        real_part = round(-b / (2 * a), 6)
        imag_part = round(math.sqrt(-disc) / (2 * a), 6)
        roots = [f"{real_part} + {imag_part}i", f"{real_part} - {imag_part}i"]
        steps.append(f"Complex roots: {roots[0]}, {roots[1]}")
        return {"ok": True, "roots": roots, "discriminant": round(disc, 6), "steps": steps}

    def evaluate_with_vars(self, expression: str, variables: Dict[str, float | int]) -> Dict[str, Any]:
        substituted = expression
        for var, val in sorted(variables.items(), key=lambda item: len(item[0]), reverse=True):
            substituted = re.sub(rf"\b{re.escape(var)}\b", str(val), substituted)
        result = self.arithmetic.evaluate(substituted)
        if result["ok"]:
            result["substituted"] = substituted
            result["variables"] = variables
        return result
