"""Smart natural-language reminder scheduler (Bangla & English time expressions)."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class SmartScheduler:
    """Parses relative/absolute reminder times and tracks due alerts persistently."""

    def __init__(self, filepath: str = "storage/memory/scheduled_reminders.json") -> None:
        self.filepath = filepath
        self._items: List[Dict[str, object]] = []
        self.load()

    def parse_due_time(self, text: str, now: Optional[datetime] = None) -> Optional[tuple[datetime, str]]:
        ref = now or datetime.now()
        cleaned = text.strip()
        lower = cleaned.lower()

        # 1. Relative English: "in 15 minutes drink water" / "in 2 hours call mom"
        m_rel_en = re.search(r"\bin\s+(\d+)\s*(s|sec|secs|second|seconds|m|min|mins|minute|minutes|h|hr|hrs|hour|hours)\b", lower)
        if m_rel_en:
            qty = int(m_rel_en.group(1))
            u = m_rel_en.group(2)
            delta = (
                timedelta(seconds=qty) if u.startswith("s")
                else timedelta(minutes=qty) if u.startswith("m")
                else timedelta(hours=qty)
            )
            task = (cleaned[:m_rel_en.start()] + " " + cleaned[m_rel_en.end():]).strip(" ,:-")
            return ref + delta, (task or "Reminder")

        # 2. Relative Bangla: "10 মিনিট পর পানি খাবো" / "2 ঘণ্টা পর কল"
        m_rel_bn = re.search(r"(\d+)\s*(সেকেন্ড|মিনিট|ঘণ্টা|ঘন্টা)\s*পর", cleaned)
        if m_rel_bn:
            qty = int(m_rel_bn.group(1))
            u = m_rel_bn.group(2)
            delta = (
                timedelta(seconds=qty) if u == "সেকেন্ড"
                else timedelta(minutes=qty) if u == "মিনিট"
                else timedelta(hours=qty)
            )
            task = (cleaned[:m_rel_bn.start()] + " " + cleaned[m_rel_bn.end():]).strip(" ,:-")
            return ref + delta, (task or "রিমাইন্ডার")

        # 3. Day + Time (Bangla/English): "কাল সকাল 8 টায় ওষুধ" / "tomorrow at 8:30 am medicine"
        day_offset = 0
        if any(k in lower for k in ("কাল", "আগামীকাল", "tomorrow")):
            day_offset = 1

        m_time = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|টায়|টায|টা|টায়|এ|ে)?", cleaned, re.IGNORECASE)
        if m_time and any(k in lower for k in ("সকাল", "দুপুর", "বিকেল", "বিকাল", "সন্ধ্যা", "রাত", "কাল", "আজ", "tomorrow", "today", "am", "pm", "at ", "টায়", "টা")):
            hour = int(m_time.group(1))
            minute = int(m_time.group(2) or 0)
            mer = (m_time.group(3) or "").lower()

            if mer == "pm" and hour < 12:
                hour += 12
            elif mer == "am" and hour == 12:
                hour = 0
            elif any(k in lower for k in ("দুপুর", "বিকেল", "বিকাল", "সন্ধ্যা", "রাত")) and hour < 12:
                if not ("রাত" in lower and hour in (12, 1, 2, 3, 4)):
                    hour += 12

            hour = max(0, min(23, hour))
            minute = max(0, min(59, minute))
            due = (ref + timedelta(days=day_offset)).replace(hour=hour, minute=minute, second=0, microsecond=0)
            if day_offset == 0 and due <= ref:
                due += timedelta(days=1)

            task = re.sub(
                r"(কাল|আগামীকাল|আজ|সকাল|দুপুর|বিকেল|বিকাল|সন্ধ্যা|রাত|tomorrow|today|at|am|pm|টায়|টা|এ)",
                " ",
                cleaned[:m_time.start()] + " " + cleaned[m_time.end():],
                flags=re.IGNORECASE,
            )
            task = re.sub(r"\s+", " ", task).strip(" ,:-।")
            return due, (task or "Reminder")

        return None

    def schedule(self, text: str, now: Optional[datetime] = None) -> Dict[str, object]:
        parsed = self.parse_due_time(text, now=now)
        if not parsed:
            return {"ok": False, "error": "Could not detect time. Example: 'in 15 minutes drink water' or 'কাল সকাল 8 টায় ওষুধ'"}
        due_dt, task = parsed
        next_id = (max(int(it["id"]) for it in self._items) + 1) if self._items else 1
        entry = {
            "id": next_id,
            "task": task,
            "due_at": due_dt.isoformat(timespec="seconds"),
            "triggered": False,
        }
        self._items.append(entry)
        self.save()
        return {"ok": True, "item": entry}

    def list_pending(self) -> List[Dict[str, object]]:
        return [it for it in self._items if not it.get("triggered")]

    def pop_due(self, now: Optional[datetime] = None) -> List[Dict[str, object]]:
        ref = now or datetime.now()
        due_now: List[Dict[str, object]] = []
        changed = False
        for it in self._items:
            if it.get("triggered"):
                continue
            try:
                due_dt = datetime.fromisoformat(str(it["due_at"]))
            except ValueError:
                continue
            if due_dt <= ref:
                it["triggered"] = True
                due_now.append(it)
                changed = True
        if changed:
            self.save()
        return due_now

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.filepath) or ".", exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as fh:
            json.dump(self._items, fh, ensure_ascii=False, indent=2)

    def load(self) -> None:
        if not os.path.exists(self.filepath):
            self._items = []
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            self._items = data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            self._items = []
