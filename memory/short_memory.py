"""Temporary short-term conversation memory."""

from __future__ import annotations

from collections import deque
from datetime import datetime, timezone
from typing import Any, Deque, Dict, List


class ShortTermMemory:
    """Stores recent turns for the active session without persisting automatically."""

    def __init__(self, max_turns: int = 20) -> None:
        self.max_turns = max_turns
        self._turns: Deque[Dict[str, Any]] = deque(maxlen=max_turns)

    def add_turn(self, role: str, text: str, language: str = "en", intent: str = "unknown") -> None:
        self._turns.append(
            {
                "role": role,
                "text": text,
                "language": language,
                "intent": intent,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    def get_recent(self, limit: int = 6) -> List[Dict[str, Any]]:
        return list(self._turns)[-limit:]

    def last_user_message(self) -> str:
        for turn in reversed(self._turns):
            if turn["role"] == "user":
                return turn["text"]
        return ""

    def clear(self) -> None:
        self._turns.clear()

    def count(self) -> int:
        return len(self._turns)
