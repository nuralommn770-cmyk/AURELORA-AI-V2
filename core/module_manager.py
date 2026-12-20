"""Module registry and lifecycle manager for AURELORA AI."""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class ModuleManager:
    """Registers, tracks health status, and exposes all AI modules."""

    def __init__(self) -> None:
        self._modules: Dict[str, Any] = {}
        self._status: Dict[str, str] = {}

    def register(self, name: str, module: Any, status: str = "ready") -> None:
        self._modules[name] = module
        self._status[name] = status

    def get(self, name: str) -> Optional[Any]:
        return self._modules.get(name)

    def set_status(self, name: str, status: str) -> None:
        if name in self._modules:
            self._status[name] = status

    def list_modules(self) -> List[Dict[str, str]]:
        return [
            {"name": name, "status": self._status.get(name, "unknown")}
            for name in sorted(self._modules.keys())
        ]

    def summary(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for st in self._status.values():
            counts[st] = counts.get(st, 0) + 1
        return counts
