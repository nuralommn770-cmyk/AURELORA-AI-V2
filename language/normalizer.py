"""Text normalization and sentence splitting for Bangla, English, and Chinese."""

from __future__ import annotations

import re
import unicodedata
from typing import List


class TextNormalizer:
    """Cleans whitespace, normalizes Unicode, and splits sentences."""

    _SENTENCE_SPLIT_RE = re.compile(r"[।?!。！？]+|\.(?=\s|$)")
    _BANGLA_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

    def normalize(self, text: str, lowercase_latin: bool = True) -> str:
        if not text:
            return ""
        cleaned = unicodedata.normalize("NFC", text)
        cleaned = cleaned.replace("\u200c", "").replace("\u200d", "")
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if lowercase_latin:
            # Lowercase only ASCII Latin characters so Bangla/Chinese remain intact.
            cleaned = re.sub(r"[A-Z]+", lambda m: m.group(0).lower(), cleaned)
        return cleaned

    def normalize_digits(self, text: str) -> str:
        """Convert Bangla digits to ASCII digits for math parsing."""
        return text.translate(self._BANGLA_DIGITS)

    def split_sentences(self, text: str) -> List[str]:
        if not text:
            return []
        parts = [p.strip() for p in self._SENTENCE_SPLIT_RE.split(text) if p.strip()]
        return parts
