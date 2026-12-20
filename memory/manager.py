"""Unified memory manager coordinating short-term, long-term, and context memory."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List

from memory.context import ContextManager
from memory.long_memory import LongTermMemory
from memory.short_memory import ShortTermMemory


class MemoryManager:
    """Provides explicit, auditable access to all AURELORA memory layers."""

    def __init__(
        self,
        memory_file: str = "storage/memory/long_term_memory.json",
        conversation_dir: str = "storage/conversations",
        max_short_turns: int = 20,
    ) -> None:
        self.short_memory = ShortTermMemory(max_turns=max_short_turns)
        self.long_memory = LongTermMemory(filepath=memory_file)
        self.context = ContextManager()
        self.conversation_dir = conversation_dir
        os.makedirs(self.conversation_dir, exist_ok=True)

    def record_turn(self, role: str, text: str, language: str = "en", intent: str = "unknown") -> None:
        self.short_memory.add_turn(role=role, text=text, language=language, intent=intent)

    def remember(self, content: str, key: str = "user_note") -> Dict[str, Any]:
        return self.long_memory.save_fact(content=content, key=key)

    def recall(self, query: str = "") -> List[Dict[str, Any]]:
        return self.long_memory.search(query)

    def forget(self, item_id: int) -> bool:
        return self.long_memory.delete_fact(item_id)

    def export_session(self) -> str:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        out_path = os.path.join(self.conversation_dir, f"session_{stamp}.json")
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(self.short_memory.get_recent(100), fh, ensure_ascii=False, indent=2)
        return out_path

    def stats(self) -> Dict[str, Any]:
        return {
            "short_term_turns": self.short_memory.count(),
            "long_term_items": len(self.long_memory.list_facts()),
            "last_intent": self.context.get("last_intent"),
            "last_topic": self.context.get("last_topic"),
        }
