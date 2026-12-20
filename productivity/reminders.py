"""Persistent offline reminders manager stored in JSON."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List


class ReminderManager:
    """Stores, lists, completes, and deletes user reminders locally."""

    def __init__(self, filepath: str = "storage/memory/reminders.json") -> None:
        self.filepath = filepath
        self._items: List[Dict[str, Any]] = []
        self.load()

    def add(self, text: str) -> Dict[str, Any]:
        cleaned = text.strip()
        if not cleaned:
            return {"ok": False, "reason": "empty_text"}
        next_id = (max(i["id"] for i in self._items) + 1) if self._items else 1
        item = {
            "id": next_id,
            "text": cleaned,
            "done": False,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self._items.append(item)
        self.save()
        return {"ok": True, "item": item}

    def list_items(self, include_done: bool = False) -> List[Dict[str, Any]]:
        if include_done:
            return list(self._items)
        return [it for it in self._items if not it.get("done")]

    def mark_done(self, item_id: int) -> bool:
        for it in self._items:
            if it["id"] == item_id:
                it["done"] = True
                self.save()
                return True
        return False

    def delete(self, item_id: int) -> bool:
        before = len(self._items)
        self._items = [it for it in self._items if it["id"] != item_id]
        if len(self._items) < before:
            self.save()
            return True
        return False

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.filepath) or ".", exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as fh:
            json.dump(self._items, fh, ensure_ascii=False, indent=2)

    def load(self) -> None:
        if not os.path.exists(self.filepath):
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, list):
                self._items = data
        except (OSError, json.JSONDecodeError):
            self._items = []
