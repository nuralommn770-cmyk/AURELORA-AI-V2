"""Offline Python learning assistant with pattern explanations and safe static checks."""

from __future__ import annotations

from typing import Dict

from coding.error_analyzer import ErrorAnalyzer
from coding.syntax_analyzer import SyntaxAnalyzer


class PythonHelper:
    """Provides Python explanations, examples, and static AST analysis."""

    _CONCEPTS: Dict[str, str] = {
        "function": "A function groups reusable logic using 'def':\n```python\ndef greet(name):\n    return f'Hello, {name}!'\n```",
        "loop": "A 'for' loop iterates over items:\n```python\nfor i in range(5):\n    print(i)\n```",
        "list": "A list stores ordered values:\n```python\nnums = [1, 2, 3]\nnums.append(4)\n```",
        "dict": "A dictionary maps keys to values:\n```python\nuser = {'name': 'Aurel', 'lang': 'bn'}\nprint(user.get('name'))\n```",
        "class": "A class defines a blueprint for objects:\n```python\nclass AI:\n    def __init__(self, name):\n        self.name = name\n```",
    }

    def __init__(self) -> None:
        self.syntax = SyntaxAnalyzer()
        self.errors = ErrorAnalyzer()

    def assist(self, query: str) -> str:
        lowered = query.lower()
        if any(err in lowered for err in ("error", "exception", "এরর", "ত্রুটি")):
            if "error" in lowered and any(
                k in lowered
                for k in ("syntaxerror", "indentationerror", "nameerror", "typeerror", "valueerror", "indexerror", "keyerror", "zerodivisionerror", "modulenotfounderror")
            ):
                return self.errors.explain(query)

        if any(k in lowered for k in ("def ", "class ", "import ", "print(", "for ")):
            analysis = self.syntax.analyze(query)
            if not analysis["valid"]:
                return f"Syntax issue on line {analysis['line']}: {analysis['message']}"
            return (
                f"Valid Python syntax. Functions: {analysis['functions']}, "
                f"Classes: {analysis['classes']}, Imports: {analysis['imports']}, "
                f"Loops: {analysis['loops']}, Conditionals: {analysis['conditionals']}."
            )

        for concept, guide in self._CONCEPTS.items():
            if concept in lowered:
                return guide

        return (
            "I can explain Python concepts (function, loop, list, dict, class), "
            "analyze Python syntax safely without executing it, and explain common errors (KeyError, TypeError, etc.)."
        )
