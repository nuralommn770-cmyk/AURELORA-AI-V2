"""Script- and keyword-based language detector for Bangla, English, and Chinese."""

from __future__ import annotations

import re
from typing import Dict


class LanguageDetector:
    """Detects primary language among bn (Bangla), en (English), and zh (Chinese)."""

    _BANGLA_RE = re.compile(r"[\u0980-\u09ff]")
    _CHINESE_RE = re.compile(r"[\u4e00-\u9fff]")
    _LATIN_RE = re.compile(r"[A-Za-z]")

    def detect(self, text: str) -> str:
        scores = self.score(text)
        best_lang = max(scores, key=scores.get)
        if scores[best_lang] == 0:
            return "en"
        return best_lang

    def score(self, text: str) -> Dict[str, float]:
        if not text:
            return {"bn": 0.0, "en": 0.0, "zh": 0.0}
        bn_count = len(self._BANGLA_RE.findall(text))
        zh_count = len(self._CHINESE_RE.findall(text))
        en_count = len(self._LATIN_RE.findall(text))
        total = bn_count + zh_count + en_count
        if total == 0:
            return {"bn": 0.0, "en": 0.0, "zh": 0.0}
        # Give CJK characters higher weight because each character conveys more meaning.
        return {
            "bn": round(bn_count / total, 3),
            "en": round(en_count / total, 3),
            "zh": round((zh_count * 2.0) / (total + zh_count), 3),
        }
