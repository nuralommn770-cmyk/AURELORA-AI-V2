"""Safe AST-based arithmetic evaluator (no unsafe eval)."""

from __future__ import annotations

import ast
import operator
from fractions import Fraction
from typing import Any, Dict, Union

Number = Union[int, float]


class ArithmeticEngine:
    """Evaluates arithmetic expressions, fractions, and percentages safely."""

    _BIN_OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }
    _UNARY_OPS = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def evaluate(self, expression: str) -> Dict[str, Any]:
        cleaned = expression.strip().replace("^", "**").replace("×", "*").replace("÷", "/")
        try:
            tree = ast.parse(cleaned, mode="eval")
            value = self._eval_node(tree.body)
            if isinstance(value, float) and value.is_integer():
                value = int(value)
            elif isinstance(value, float):
                value = round(value, 6)
            return {"ok": True, "expression": expression.strip(), "result": value}
        except ZeroDivisionError:
            return {"ok": False, "error": "Division by zero is undefined."}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": f"Invalid arithmetic expression: {exc}"}

    def _eval_node(self, node: ast.AST) -> Number:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self._BIN_OPS:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent too large for safe offline calculation.")
            return self._BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self._UNARY_OPS:
            return self._UNARY_OPS[type(node.op)](self._eval_node(node.operand))
        raise ValueError("Unsupported operation in arithmetic expression.")

    def percentage(self, percent: float, total: float) -> float:
        return round((percent / 100.0) * total, 6)

    def add_fractions(self, frac_a: str, frac_b: str) -> str:
        result = Fraction(frac_a.strip()) + Fraction(frac_b.strip())
        return str(result)
