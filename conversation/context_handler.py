"""Multi-turn follow-up and context resolution helper."""

from __future__ import annotations

from typing import Optional

from memory.manager import MemoryManager


class ContextHandler:
    """Resolves common follow-up cues using recent conversation state."""

    _REPEAT_CUES = {"again", "repeat", "say again", "আবার", "আবার বলো", "পুনরায় বলো", "再说一遍"}
    _MORE_CUES = {"more", "tell me more", "explain more", "আরো", "আরও", "আরো বলো", "আরও বলো", "বুঝিয়ে বলো"}

    def handle_followup(self, text: str, memory: MemoryManager) -> Optional[str]:
        cleaned = text.strip().lower().rstrip(".!?।")
        if cleaned in self._REPEAT_CUES:
            for turn in reversed(memory.short_memory.get_recent(6)):
                if turn["role"] == "assistant":
                    return f"(Repeated) {turn['text']}"
        if cleaned in self._MORE_CUES:
            last_topic = memory.context.get("last_topic")
            if last_topic:
                return (
                    f"We were discussing '{last_topic}'. You can ask a specific follow-up question, "
                    f"or teach me more about it with /teach <question> = <answer>."
                )
        return None
