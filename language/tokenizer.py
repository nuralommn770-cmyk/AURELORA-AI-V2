"""Custom rule-based tokenizer for Bangla, English, and Chinese."""

from __future__ import annotations

import re
from typing import List


class Tokenizer:
    """Segments mixed Bangla, English, numeric, and Chinese text into tokens."""

    _TOKEN_RE = re.compile(
        r"[\u4e00-\u9fff]"                      # Individual CJK characters
        r"|[\u0980-\u09ff]+"                    # Bangla words
        r"|[A-Za-z][A-Za-z0-9_']*"              # English/ASCII words
        r"|\d+(?:\.\d+)?"                       # Integers & decimals
        r"|[+\-*/=^%()<>]+"                     # Math / comparison operators
        r"|[।?!.,:;\"'。！？，；：]"             # Punctuation
    )

    def tokenize(self, text: str) -> List[str]:
        if not text:
            return []
        return self._TOKEN_RE.findall(text)

    def word_tokens(self, text: str) -> List[str]:
        """Return content tokens excluding punctuation."""
        punct = set("।?!.,:;\"'。！？，；：()")
        return [tok for tok in self.tokenize(text) if tok not in punct]
