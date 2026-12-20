"""Basic rule-based grammar analyzer and entity extractor."""

from __future__ import annotations

import re
from typing import Any, Dict, List


class GrammarAnalyzer:
    """Identifies sentence type, question cues, and basic entities."""

    _QUESTION_WORDS_EN = {"what", "who", "where", "when", "why", "how", "which", "is", "are", "can", "do", "does"}
    _QUESTION_WORDS_BN = {"কি", "কী", "কে", "কোথায়", "কোথায়", "কখন", "কেন", "কিভাবে", "কীভাবে", "কোন", "কত"}
    _QUESTION_WORDS_ZH = {"什么", "谁", "哪里", "什么时候", "为什么", "怎么", "多少", "吗", "哪"}

    _NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?\b")
    _VARIABLE_ASSIGN_RE = re.compile(r"\b([A-Za-z])\s*=\s*(-?\d+(?:\.\d+)?)\b")

    def analyze(self, text: str, language: str, tokens: List[str]) -> Dict[str, Any]:
        is_question = "?" in text or "？" in text
        lower_tokens = {t.lower() for t in tokens}

        if not is_question:
            if language == "en" and lower_tokens.intersection(self._QUESTION_WORDS_EN):
                is_question = True
            elif language == "bn" and lower_tokens.intersection(self._QUESTION_WORDS_BN):
                is_question = True
            elif language == "zh" and any(q in text for q in self._QUESTION_WORDS_ZH):
                is_question = True

        entities = self.extract_entities(text)
        sentence_type = "question" if is_question else "statement"
        if text.strip().startswith("/"):
            sentence_type = "command"

        return {
            "sentence_type": sentence_type,
            "is_question": is_question,
            "token_count": len(tokens),
            "entities": entities,
        }

    def extract_entities(self, text: str) -> Dict[str, Any]:
        numbers = [float(n) if "." in n else int(n) for n in self._NUMBER_RE.findall(text)]
        assignments = {
            var: (float(val) if "." in val else int(val))
            for var, val in self._VARIABLE_ASSIGN_RE.findall(text)
        }
        return {"numbers": numbers, "assignments": assignments}
