"""Common Python error explainer."""

from __future__ import annotations

from typing import Dict


class ErrorAnalyzer:
    """Explains common Python exceptions in beginner-friendly terms."""

    _EXPLANATIONS: Dict[str, str] = {
        "syntaxerror": "Python could not parse your code. Check missing colons (:), brackets, quotes, or indentation.",
        "indentationerror": "Your spaces/tabs alignment is inconsistent. Use 4 spaces per indentation level.",
        "nameerror": "You used a variable or function name before defining or importing it.",
        "typeerror": "An operation was applied to incompatible data types (for example, adding str and int).",
        "valueerror": "The data type is right, but the value is invalid (for example, int('abc')).",
        "indexerror": "You tried to access a list index outside its valid range.",
        "keyerror": "That key does not exist in the dictionary. Use .get(key) to handle missing keys safely.",
        "zerodivisionerror": "You cannot divide a number by zero. Guard with 'if denominator != 0:'.",
        "modulenotfounderror": "Python cannot find the module you tried to import. Check the name or offline installation.",
    }

    def explain(self, text: str) -> str:
        lowered = text.lower()
        for err_name, desc in self._EXPLANATIONS.items():
            if err_name in lowered:
                return f"{err_name.title()}: {desc}"
        return "I did not recognize a specific Python error name. Share the exact error type (e.g., SyntaxError, KeyError)."
