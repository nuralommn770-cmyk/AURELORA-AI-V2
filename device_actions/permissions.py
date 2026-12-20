"""Permission and confirmation gate manager for safe phone actions."""

from __future__ import annotations

from typing import Any, Dict, Optional


class ActionPermissionGate:
    """Requires explicit user approval before risky actions like calls or SMS."""

    _YES_WORDS = {"yes", "y", "ok", "okay", "confirm", "sure", "do it", "হ্যাঁ", "হ্যা", "জি", "ঠিক আছে", "করো", "দাও", "পাঠাও", "好的", "确认", "是"}
    _NO_WORDS = {"no", "n", "cancel", "stop", "abort", "dont", "don't", "না", "বাতিল", "থামো", "করো না", "পাঠাবে না", "不要", "取消"}

    def __init__(self) -> None:
        self.pending_action: Optional[Dict[str, Any]] = None

    def request_confirmation(self, action: Dict[str, Any], prompt_text: str) -> str:
        self.pending_action = action
        return prompt_text

    def has_pending(self) -> bool:
        return self.pending_action is not None

    def classify_reply(self, text: str) -> Optional[bool]:
        cleaned = text.strip().lower().rstrip(".!?।")
        if cleaned in self._YES_WORDS:
            return True
        if cleaned in self._NO_WORDS:
            return False
        return None

    def consume(self) -> Optional[Dict[str, Any]]:
        act = self.pending_action
        self.pending_action = None
        return act

    def clear(self) -> None:
        self.pending_action = None
