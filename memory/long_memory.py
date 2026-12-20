"""Persistent long-term memory with credential protection and user CRUD controls."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class LongTermMemory:
    """Stores approved user facts and preferences safely in JSON."""

    _SECRET_RE = re.compile(
        r"\b(password|passwd|pin|cvv|otp|api[_\s-]?key|secret[_\s-]?key|token|পাসওয়ার্ড|পিন)\b",
        re.IGNORECASE,
    )

    def __init__(self, filepath: str = "storage/memory/long_term_memory.json") -> None:
        self.filepath = filepath
        self._items: List[Dict[str, Any]] = []
        self._preferences: Dict[str, str] = {}
        self.load()

    def contains_secret(self, text: str) -> bool:
        return bool(self._SECRET_RE.search(text))

    def save_fact(self, content: str, key: str = "note", source: str = "user_approved") -> Dict[str, Any]:
        cleaned = content.strip()
        if not cleaned:
            return {"saved": False, "reason": "empty_content"}
        if self.contains_secret(cleaned):
            return {"saved": False, "reason": "blocked_sensitive_credential"}

        entry = {
            "id": (self._items[-1]["id"] + 1) if self._items else 1,
            "key": key.strip().lower(),
            "content": cleaned,
            "source": source,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self._items.append(entry)
        self.save()
        return {"saved": True, "item": entry}

    def list_facts(self) -> List[Dict[str, Any]]:
        return list(self._items)

    def search(self, query: str) -> List[Dict[str, Any]]:
        q = query.lower().strip()
        if not q:
            return self.list_facts()
        words = [w for w in re.findall(r"[\u0980-\u09ff]+|[\u4e00-\u9fff]|[a-z0-9]+", q) if len(w) > 1]
        matches = []
        for item in self._items:
            hay = f"{item['key']} {item['content']}".lower()
            if q in hay or any(w in hay for w in words):
                matches.append(item)
        return matches

    def update_fact(self, item_id: int, new_content: str) -> bool:
        if self.contains_secret(new_content):
            return False
        for item in self._items:
            if item["id"] == item_id:
                item["content"] = new_content.strip()
                item["updated_at"] = datetime.now(timezone.utc).isoformat()
                self.save()
                return True
        return False

    def delete_fact(self, item_id: int) -> bool:
        before = len(self._items)
        self._items = [item for item in self._items if item["id"] != item_id]
        if len(self._items) < before:
            self.save()
            return True
        return False

    def clear_all(self) -> int:
        count = len(self._items)
        self._items = []
        self.save()
        return count

    def set_preference(self, pref_key: str, pref_value: str) -> None:
        self._preferences[pref_key] = pref_value
        self.save()

    def get_preference(self, pref_key: str, default: Optional[str] = None) -> Optional[str]:
        return self._preferences.get(pref_key, default)

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.filepath) or ".", exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as fh:
            json.dump(
                {"items": self._items, "preferences": self._preferences},
                fh,
                ensure_ascii=False,
                indent=2,
            )

    def load(self) -> None:
        if not os.path.exists(self.filepath):
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data.get("items"), list):
                self._items = data["items"]
            if isinstance(data.get("preferences"), dict):
                self._preferences = data["preferences"]
        except (OSError, json.JSONDecodeError):
            self._items = []
            self._preferences = {}
