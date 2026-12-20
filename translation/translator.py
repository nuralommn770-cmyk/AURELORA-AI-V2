"""Offline dictionary & rule-based translator across Bangla, English, and Chinese."""

from __future__ import annotations

import re
from typing import Any, Dict

from language.detector import LanguageDetector
from translation.dictionary import TranslationDictionary
from translation.grammar_rules import TranslationGrammarRules


class Translator:
    """Translates known phrases/words offline and reports coverage honestly."""

    def __init__(self) -> None:
        self.dictionary = TranslationDictionary()
        self.rules = TranslationGrammarRules()
        self.detector = LanguageDetector()
        self.translation_memory: Dict[tuple[str, str, str], str] = {}

    def translate(self, text: str, target_lang: str, source_lang: str | None = None) -> Dict[str, Any]:
        cleaned = text.strip()
        if not cleaned:
            return {"ok": False, "error": "Empty text."}
        src = source_lang or self.detector.detect(cleaned)
        if src == target_lang:
            return {
                "ok": True,
                "source_lang": src,
                "target_lang": target_lang,
                "translation": cleaned,
                "coverage": 1.0,
                "note": "same_language",
            }

        mem_key = (src, target_lang, cleaned.lower())
        if mem_key in self.translation_memory:
            return {
                "ok": True,
                "source_lang": src,
                "target_lang": target_lang,
                "translation": self.translation_memory[mem_key],
                "coverage": 1.0,
                "note": "translation_memory",
            }

        # Exact phrase match first
        exact = self.dictionary.lookup(cleaned, src, target_lang)
        if exact:
            final = self.rules.finalize(exact, target_lang)
            self.translation_memory[mem_key] = final
            return {
                "ok": True,
                "source_lang": src,
                "target_lang": target_lang,
                "translation": final,
                "coverage": 1.0,
                "note": "dictionary_exact",
            }

        # Word-by-word fallback with honest coverage score
        tokens = re.findall(r"[\u4e00-\u9fff]|[\u0980-\u09ff]+|[A-Za-z]+", cleaned)
        if not tokens:
            return {"ok": False, "error": "No translatable tokens found."}
        out = []
        matched = 0
        for tok in tokens:
            hit = self.dictionary.lookup(tok, src, target_lang)
            if hit:
                out.append(hit)
                matched += 1
            else:
                out.append(tok)
        coverage = round(matched / len(tokens), 2)
        if matched == 0:
            return {
                "ok": False,
                "source_lang": src,
                "target_lang": target_lang,
                "coverage": 0.0,
                "error": "No matching words in my current offline dictionary.",
            }
        sep = "" if target_lang == "zh" else " "
        final = self.rules.finalize(sep.join(out), target_lang)
        return {
            "ok": True,
            "source_lang": src,
            "target_lang": target_lang,
            "translation": final,
            "coverage": coverage,
            "note": "partial_dictionary" if coverage < 1.0 else "dictionary_word_by_word",
        }
