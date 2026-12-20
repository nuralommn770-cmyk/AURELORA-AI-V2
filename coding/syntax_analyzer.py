"""AST-based static Python syntax and structure analyzer."""

from __future__ import annotations

import ast
from typing import Any, Dict, List


class SyntaxAnalyzer:
    """Parses Python code without executing it and summarizes its structure."""

    def analyze(self, code: str) -> Dict[str, Any]:
        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            return {
                "valid": False,
                "error_type": "SyntaxError",
                "line": exc.lineno,
                "message": exc.msg,
            }

        functions: List[str] = []
        classes: List[str] = []
        imports: List[str] = []
        loops = 0
        conditionals = 0

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append(node.name)
            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.Import):
                    imports.extend(alias.name for alias in node.names)
                elif node.module:
                    imports.append(node.module)
            elif isinstance(node, (ast.For, ast.While)):
                loops += 1
            elif isinstance(node, ast.If):
                conditionals += 1

        return {
            "valid": True,
            "functions": sorted(functions),
            "classes": sorted(classes),
            "imports": sorted(set(imports)),
            "loops": loops,
            "conditionals": conditionals,
        }
