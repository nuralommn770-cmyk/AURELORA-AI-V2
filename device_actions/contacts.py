"""Persistent offline contact book using JSON aliases + optional Termux:API."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Dict, List


class ContactResolver:
    """Resolves contact names to phone numbers offline and persists user aliases."""

    def __init__(self, contacts_file: str = "storage/memory/contacts.json") -> None:
        self.contacts_file = contacts_file
        self.aliases: Dict[str, str] = {}
        self.load()

    def load(self) -> None:
        if not os.path.exists(self.contacts_file):
            return
        try:
            with open(self.contacts_file, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, dict):
                self.aliases = {str(k).lower(): str(v) for k, v in data.items()}
        except (OSError, json.JSONDecodeError):
            self.aliases = {}

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.contacts_file) or ".", exist_ok=True)
        with open(self.contacts_file, "w", encoding="utf-8") as fh:
            json.dump(self.aliases, fh, ensure_ascii=False, indent=2)

    def add_alias(self, name: str, number: str) -> None:
        self.aliases[name.strip().lower()] = number.strip()
        self.save()

    def delete_alias(self, name: str) -> bool:
        key = name.strip().lower()
        if key in self.aliases:
            del self.aliases[key]
            self.save()
            return True
        return False

    def list_aliases(self) -> Dict[str, str]:
        return dict(sorted(self.aliases.items()))

    def _load_termux_contacts(self) -> List[Dict[str, str]]:
        if shutil.which("termux-contact-list") is None:
            return []
        try:
            proc = subprocess.run(
                ["termux-contact-list"],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            data = json.loads(proc.stdout or "[]")
            return data if isinstance(data, list) else []
        except Exception:  # noqa: BLE001
            return []

    def find(self, name_or_number: str) -> List[Dict[str, str]]:
        query = name_or_number.strip()
        if not query:
            return []

        digits = query.replace("+", "").replace("-", "").replace(" ", "")
        if digits.isdigit() and len(digits) >= 3:
            return [{"name": query, "number": query}]

        low = query.lower()
        if low in self.aliases:
            return [{"name": query, "number": self.aliases[low]}]

        matches: List[Dict[str, str]] = []
        for k, v in self.aliases.items():
            if low in k:
                matches.append({"name": k, "number": v})
        if matches:
            return matches[:5]

        for item in self._load_termux_contacts():
            c_name = str(item.get("name", ""))
            c_num = str(item.get("number", ""))
            if low in c_name.lower() and c_num:
                matches.append({"name": c_name, "number": c_num})
        return matches[:5]
