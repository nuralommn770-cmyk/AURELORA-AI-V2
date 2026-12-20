"""Pure-Python Multinomial Naive Bayes intent classifier trained from scratch."""

from __future__ import annotations

import json
import math
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple


class IntentTrainer:
    """Trains, saves, loads, and predicts intents without external ML libraries."""

    _TOKEN_RE = re.compile(r"[\u4e00-\u9fff]|[\u0980-\u09ff]+|[a-z0-9]+")

    def __init__(self, model_path: str = "models/intent/intent_model_v1.json") -> None:
        self.model_path = model_path
        self.version = "1.0"
        self.class_counts: Dict[str, int] = {}
        self.token_counts: Dict[str, Dict[str, int]] = {}
        self.vocab: set[str] = set()
        self.total_docs = 0
        self.trained_at = ""

    def _tokenize(self, text: str) -> List[str]:
        return self._TOKEN_RE.findall(text.lower())

    def train(self, examples: List[Dict[str, Any]]) -> Dict[str, Any]:
        class_counter: Counter[str] = Counter()
        token_counter: Dict[str, Counter[str]] = defaultdict(Counter)
        vocab: set[str] = set()

        for ex in examples:
            intent = str(ex["intent"]).strip()
            tokens = self._tokenize(str(ex["input"]))
            if not tokens:
                continue
            class_counter[intent] += 1
            for tok in tokens:
                token_counter[intent][tok] += 1
                vocab.add(tok)

        self.class_counts = dict(class_counter)
        self.token_counts = {k: dict(v) for k, v in token_counter.items()}
        self.vocab = vocab
        self.total_docs = sum(self.class_counts.values())
        self.trained_at = datetime.now(timezone.utc).isoformat()
        return {
            "total_docs": self.total_docs,
            "num_classes": len(self.class_counts),
            "vocab_size": len(self.vocab),
            "classes": sorted(self.class_counts.keys()),
        }

    def predict(self, text: str) -> Tuple[str, float]:
        if self.total_docs == 0 or not self.class_counts:
            return "unknown", 0.0
        tokens = self._tokenize(text)
        if not tokens:
            return "unknown", 0.0

        vocab_size = max(len(self.vocab), 1)
        log_probs: Dict[str, float] = {}
        for cls, doc_count in self.class_counts.items():
            prior = math.log((doc_count + 1) / (self.total_docs + len(self.class_counts)))
            cls_tokens = self.token_counts.get(cls, {})
            total_cls_tokens = sum(cls_tokens.values())
            score = prior
            for tok in tokens:
                count = cls_tokens.get(tok, 0)
                score += math.log((count + 1) / (total_cls_tokens + vocab_size))
            log_probs[cls] = score

        max_log = max(log_probs.values())
        exp_scores = {cls: math.exp(val - max_log) for cls, val in log_probs.items()}
        denom = sum(exp_scores.values()) or 1.0
        best_cls = max(exp_scores, key=exp_scores.get)
        return best_cls, round(exp_scores[best_cls] / denom, 4)

    def save(self) -> str:
        os.makedirs(os.path.dirname(self.model_path) or ".", exist_ok=True)
        payload = {
            "version": self.version,
            "trained_at": self.trained_at,
            "total_docs": self.total_docs,
            "class_counts": self.class_counts,
            "token_counts": self.token_counts,
            "vocab": sorted(self.vocab),
        }
        with open(self.model_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
        return self.model_path

    def load(self) -> bool:
        if not os.path.exists(self.model_path):
            return False
        try:
            with open(self.model_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            self.version = str(data.get("version", "1.0"))
            self.trained_at = str(data.get("trained_at", ""))
            self.total_docs = int(data.get("total_docs", 0))
            self.class_counts = dict(data.get("class_counts", {}))
            self.token_counts = dict(data.get("token_counts", {}))
            self.vocab = set(data.get("vocab", []))
            return self.total_docs > 0
        except (OSError, json.JSONDecodeError, ValueError):
            return False
