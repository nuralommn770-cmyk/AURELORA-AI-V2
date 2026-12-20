"""Lightweight offline local document reader & extractive summarizer (.txt, .md, .csv)."""

from __future__ import annotations

import os
import re
from typing import Dict, List


class LocalDocumentReader:
    """Reads, summarizes, and searches small local text files safely within phone RAM limits."""

    _ALLOWED_EXT = {".txt", ".md", ".csv", ".log", ".json"}
    _MAX_BYTES = 2 * 1024 * 1024  # 2 MB cap for 4 GB RAM Android safety

    def read_file(self, filepath: str) -> Dict[str, object]:
        path = os.path.expanduser(filepath.strip().strip('"').strip("'"))
        if not os.path.isfile(path):
            return {"ok": False, "error": f"File not found: {path}"}
        _, ext = os.path.splitext(path.lower())
        if ext not in self._ALLOWED_EXT:
            return {"ok": False, "error": f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(self._ALLOWED_EXT))}"}
        size = os.path.getsize(path)
        if size > self._MAX_BYTES:
            return {"ok": False, "error": f"File too large ({size} bytes). Max supported: 2 MB."}
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                content = fh.read()
        except OSError as exc:
            return {"ok": False, "error": str(exc)}
        lines = content.splitlines()
        words = len(content.split())
        return {
            "ok": True,
            "path": path,
            "size_bytes": size,
            "lines": len(lines),
            "words": words,
            "content": content,
        }

    def summarize(self, filepath: str, max_sentences: int = 3) -> Dict[str, object]:
        loaded = self.read_file(filepath)
        if not loaded["ok"]:
            return loaded
        text = str(loaded["content"])
        sentences = [s.strip() for s in re.split(r"(?<=[.!?।])\s+|\n+", text) if len(s.strip()) > 12]
        if not sentences:
            return {"ok": True, "path": loaded["path"], "summary": text[:300].strip(), "lines": loaded["lines"], "words": loaded["words"]}

        # Simple word-frequency extractive scoring (pure stdlib)
        freq: Dict[str, int] = {}
        for tok in re.findall(r"[\u0980-\u09ff]+|[\u4e00-\u9fff]|[a-zA-Z0-9]+", text.lower()):
            if len(tok) > 2:
                freq[tok] = freq.get(tok, 0) + 1

        scored: List[tuple[float, int, str]] = []
        for idx, sent in enumerate(sentences):
            toks = re.findall(r"[\u0980-\u09ff]+|[\u4e00-\u9fff]|[a-zA-Z0-9]+", sent.lower())
            if not toks:
                continue
            score = sum(freq.get(t, 0) for t in toks) / (len(toks) ** 0.5)
            scored.append((score, idx, sent))

        top = sorted(sorted(scored, key=lambda x: x[0], reverse=True)[:max_sentences], key=lambda x: x[1])
        summary_text = " ".join(s for _, _, s in top)
        return {
            "ok": True,
            "path": loaded["path"],
            "lines": loaded["lines"],
            "words": loaded["words"],
            "summary": summary_text,
        }
