"""Lightweight punctuation and formatting rules for translation output."""

from __future__ import annotations


class TranslationGrammarRules:
    """Applies simple target-language punctuation and cleanup rules."""

    def finalize(self, text: str, target_lang: str) -> str:
        cleaned = text.strip()
        if not cleaned:
            return ""
        if target_lang == "bn" and cleaned.endswith("."):
            cleaned = cleaned[:-1] + "।"
        if target_lang == "zh" and cleaned.endswith("."):
            cleaned = cleaned[:-1] + "。"
        return cleaned
