"""Persistent vocabulary manager for AURELORA AI."""

from __future__ import annotations

import json
import os
from typing import Dict, List


class VocabularyManager:
    """Tracks token frequencies and word-to-ID mappings offline."""

    def __init__(self, filepath: str = "models/vocabulary/vocabulary.json") -> None:
        self.filepath = filepath
        self.word_to_id: Dict[str, int] = {"<PAD>": 0, "<UNK>": 1}
        self.counts: Dict[str, int] = {}
        self.load()

    def add_tokens(self, tokens: List[str], language: str = "unknown") -> int:
        added = 0
        for tok in tokens:
            self.counts[tok] = self.counts.get(tok, 0) + 1
            if tok not in self.word_to_id:
                self.word_to_id[tok] = len(self.word_to_id)
                added += 1
        return added

    def encode(self, tokens: List[str]) -> List[int]:
        unk = self.word_to_id["<UNK>"]
        return [self.word_to_id.get(tok, unk) for tok in tokens]

    def size(self) -> int:
        return len(self.word_to_id)

    def top_words(self, limit: int = 10) -> List[tuple[str, int]]:
        return sorted(self.counts.items(), key=lambda item: item[1], reverse=True)[:limit]

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.filepath) or ".", exist_ok=True)
        payload = {"word_to_id": self.word_to_id, "counts": self.counts}
        with open(self.filepath, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)

    def load(self) -> None:
        if not os.path.exists(self.filepath):
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data.get("word_to_id"), dict):
                self.word_to_id = data["word_to_id"]
            if isinstance(data.get("counts"), dict):
                self.counts = data["counts"]
        except (OSError, json.JSONDecodeError):
            pass
