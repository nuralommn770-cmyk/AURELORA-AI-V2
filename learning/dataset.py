"""Dataset manager for loading and saving AURELORA training examples."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List


class DatasetManager:
    """Loads structured JSON datasets from disk."""

    def __init__(self, datasets_dir: str = "datasets") -> None:
        self.datasets_dir = datasets_dir

    def load_json(self, relative_path: str) -> List[Dict[str, Any]]:
        full_path = os.path.join(self.datasets_dir, relative_path)
        if not os.path.exists(full_path):
            return []
        try:
            with open(full_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            return []

    def save_json(self, relative_path: str, records: List[Dict[str, Any]]) -> str:
        full_path = os.path.join(self.datasets_dir, relative_path)
        os.makedirs(os.path.dirname(full_path) or ".", exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as fh:
            json.dump(records, fh, ensure_ascii=False, indent=2)
        return full_path

    def inventory(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        if not os.path.isdir(self.datasets_dir):
            return counts
        for root, _, files in os.walk(self.datasets_dir):
            for fname in sorted(files):
                if fname.endswith(".json"):
                    full = os.path.join(root, fname)
                    rel = os.path.relpath(full, self.datasets_dir)
                    try:
                        with open(full, "r", encoding="utf-8") as fh:
                            data = json.load(fh)
                        counts[rel] = len(data) if isinstance(data, list) else 0
                    except (OSError, json.JSONDecodeError):
                        counts[rel] = -1
        return counts
