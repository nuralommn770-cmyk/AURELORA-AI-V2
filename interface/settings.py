"""Configuration loader and saver for AURELORA AI."""

from __future__ import annotations

import json
import os
from typing import Any, Dict


class Settings:
    """Reads and manages config.json cleanly."""

    def __init__(self, config_path: str = "config.json") -> None:
        self.config_path = config_path
        self.data: Dict[str, Any] = {}
        self.load()

    def load(self) -> Dict[str, Any]:
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        with open(self.config_path, "r", encoding="utf-8") as fh:
            self.data = json.load(fh)
        return self.data

    def get(self, key_path: str, default: Any = None) -> Any:
        current: Any = self.data
        for part in key_path.split("."):
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return default
        return current
