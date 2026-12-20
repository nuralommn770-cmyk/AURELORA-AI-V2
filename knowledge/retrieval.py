"""Offline keyword-overlap knowledge retriever."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from knowledge.classifier import TopicClassifier
from knowledge.database import KnowledgeDatabase
from knowledge.verification import KnowledgeVerifier


class KnowledgeRetriever:
    """Searches stored facts using token overlap and topic matching."""

    _STOP_WORDS = {
        "what", "is", "are", "the", "a", "an", "of", "in", "to", "for", "me", "about", "tell",
        "who", "where", "when", "why", "how", "explain", "can", "you", "do", "does",
        "কি", "কী", "কে", "হয়", "হয়", "এবং", "ও", "এর", "বলো", "জানাও", "আমাকে", "একটি",
        "什么", "是", "的", "吗", "我", "你",
    }

    def __init__(self, db: KnowledgeDatabase) -> None:
        self.db = db
        self.classifier = TopicClassifier()
        self.verifier = KnowledgeVerifier()

    def _tokens(self, text: str) -> set[str]:
        raw = re.findall(r"[\u4e00-\u9fff]|[\u0980-\u09ff]+|[a-zA-Z0-9]+", text.lower())
        return {t for t in raw if t not in self._STOP_WORDS and len(t) > 0}

    def search(self, query: str, language: Optional[str] = None, limit: int = 3) -> List[Dict[str, Any]]:
        q_tokens = self._tokens(query)
        if not q_tokens:
            return []
        predicted_topic = self.classifier.classify(query)
        candidates = self.db.all_facts()
        scored: List[Dict[str, Any]] = []

        for fact in candidates:
            target_text = f"{fact['question']} {fact['keywords']} {fact['topic']}"
            t_tokens = self._tokens(target_text)
            if not t_tokens:
                continue
            overlap = q_tokens.intersection(t_tokens)
            if not overlap:
                continue
            match_score = len(overlap) / max(len(q_tokens), 1)
            if fact["topic"] == predicted_topic and predicted_topic != "general_knowledge":
                match_score = min(1.0, match_score + 0.12)
            if language and fact["language"] == language:
                match_score = min(1.0, match_score + 0.08)

            confidence = self.verifier.assess_confidence(fact["verification_status"], match_score)
            result = dict(fact)
            result["match_score"] = round(match_score, 3)
            result["final_confidence"] = confidence
            result["epistemic_label"] = self.verifier.label(confidence)
            scored.append(result)

        scored.sort(key=lambda r: (r["final_confidence"], r["match_score"]), reverse=True)
        return scored[:limit]
