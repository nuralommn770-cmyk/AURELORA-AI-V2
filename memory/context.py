"""Tracks active conversation context (topic, variables, last intent)."""

from __future__ import annotations

from typing import Any, Dict


class ContextManager:
    """Maintains lightweight session state for follow-up understanding."""

    def __init__(self) -> None:
        self.state: Dict[str, Any] = {
            "active_language": "bn",
            "last_topic": None,
            "last_intent": None,
            "variables": {},
            "turn_count": 0,
        }

    def update(self, language: str, intent: str, topic: str | None = None, variables: Dict[str, Any] | None = None) -> None:
        self.state["active_language"] = language
        self.state["last_intent"] = intent
        if topic:
            self.state["last_topic"] = topic
        if variables:
            self.state["variables"].update(variables)
        self.state["turn_count"] += 1

    def get(self, key: str, default: Any = None) -> Any:
        return self.state.get(key, default)

    def reset(self) -> None:
        self.state = {
            "active_language": self.state.get("active_language", "bn"),
            "last_topic": None,
            "last_intent": None,
            "variables": {},
            "turn_count": 0,
        }
