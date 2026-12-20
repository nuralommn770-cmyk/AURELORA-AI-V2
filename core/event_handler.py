"""Lightweight publish-subscribe event bus for AURELORA AI."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List


EventCallback = Callable[[Dict[str, Any]], None]


class EventHandler:
    """Dispatches internal lifecycle and interaction events."""

    def __init__(self) -> None:
        self._listeners: Dict[str, List[EventCallback]] = defaultdict(list)
        self._history: List[Dict[str, Any]] = []

    def subscribe(self, event_name: str, callback: EventCallback) -> None:
        if callback not in self._listeners[event_name]:
            self._listeners[event_name].append(callback)

    def unsubscribe(self, event_name: str, callback: EventCallback) -> None:
        if callback in self._listeners[event_name]:
            self._listeners[event_name].remove(callback)

    def emit(self, event_name: str, payload: Dict[str, Any] | None = None) -> None:
        event = {
            "event": event_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": payload or {},
        }
        self._history.append(event)
        if len(self._history) > 200:
            self._history = self._history[-200:]
        for cb in list(self._listeners.get(event_name, [])):
            cb(event)

    def recent_events(self, limit: int = 20) -> List[Dict[str, Any]]:
        return self._history[-limit:]
