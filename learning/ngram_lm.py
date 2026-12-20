"""Pure-Python Statistical Trigram/Bigram Language Model for offline text generation.

Runs fast in < 2 MB RAM on Android 12 ARM64 / Termux with zero external dependencies.
Supports Bangla, English, and Chinese text via token-level Stupid Backoff.
"""

from __future__ import annotations

import json
import os
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Dict, List, Tuple


class NgramLanguageModel:
    """Lightweight trigram + bigram + unigram LM with backoff and save/load support."""

    _TOKEN_RE = re.compile(r"[\u4e00-\u9fff]|[\u0980-\u09ff]+|[A-Za-z0-9']+|[।.?!,。！？]")
    _BOS = "<BOS>"
    _EOS = "<EOS>"

    def __init__(self, model_path: str = "models/experimental/ngram_lm_v1.json") -> None:
        self.model_path = model_path
        self.unigrams: Counter[str] = Counter()
        self.bigrams: Dict[str, Counter[str]] = defaultdict(Counter)
        self.trigrams: Dict[str, Counter[str]] = defaultdict(Counter)
        self.total_tokens = 0
        self.trained_sentences = 0
        self.trained_at = ""

    def tokenize(self, text: str) -> List[str]:
        return self._TOKEN_RE.findall(text.strip())

    def _detokenize(self, tokens: List[str]) -> str:
        if not tokens:
            return ""
        out: List[str] = []
        punct = set("।.?!,。！？")
        for tok in tokens:
            if not out:
                out.append(tok)
            elif tok in punct:
                out[-1] = out[-1] + tok
            elif re.fullmatch(r"[\u4e00-\u9fff]", tok) and re.fullmatch(r"[\u4e00-\u9fff]", out[-1][-1]):
                out[-1] = out[-1] + tok
            else:
                out.append(tok)
        return " ".join(out)

    def train(self, sentences: List[str]) -> Dict[str, object]:
        self.unigrams.clear()
        self.bigrams.clear()
        self.trigrams.clear()
        self.total_tokens = 0
        self.trained_sentences = 0

        for raw in sentences:
            toks = self.tokenize(raw)
            if len(toks) < 2:
                continue
            self.trained_sentences += 1
            padded = [self._BOS, self._BOS] + toks + [self._EOS]
            for i in range(2, len(padded)):
                w0, w1, w2 = padded[i - 2], padded[i - 1], padded[i]
                self.unigrams[w2] += 1
                self.bigrams[w1][w2] += 1
                self.trigrams[f"{w0}||{w1}"][w2] += 1
                self.total_tokens += 1

        self.trained_at = datetime.now(timezone.utc).isoformat()
        return {
            "sentences": self.trained_sentences,
            "total_tokens": self.total_tokens,
            "vocab_size": len(self.unigrams),
            "bigrams": len(self.bigrams),
            "trigrams": len(self.trigrams),
        }

    def _sample(self, counter: Counter[str], temperature: float, rng: random.Random) -> str:
        items = list(counter.items())
        if len(items) == 1 or temperature <= 0.1:
            return max(items, key=lambda kv: kv[1])[0]
        # Temperature-scaled weights
        inv_t = 1.0 / max(temperature, 0.1)
        weights = [(max(count, 1) ** inv_t) for _, count in items]
        total = sum(weights) or 1.0
        r = rng.random() * total
        acc = 0.0
        for (tok, _), w in zip(items, weights):
            acc += w
            if r <= acc:
                return tok
        return items[-1][0]

    def generate(
        self,
        prompt: str = "",
        max_new_tokens: int = 18,
        temperature: float = 0.7,
        seed: int | None = None,
    ) -> str:
        if self.total_tokens == 0:
            return ""
        rng = random.Random(seed)
        prompt_toks = self.tokenize(prompt)
        history = [self._BOS, self._BOS] + prompt_toks
        generated: List[str] = list(prompt_toks)

        for _ in range(max_new_tokens):
            w0, w1 = history[-2], history[-1]
            tri_key = f"{w0}||{w1}"
            if tri_key in self.trigrams and self.trigrams[tri_key]:
                nxt = self._sample(self.trigrams[tri_key], temperature, rng)
            elif w1 in self.bigrams and self.bigrams[w1]:
                nxt = self._sample(self.bigrams[w1], temperature, rng)
            else:
                # Fallback to unigram excluding BOS/EOS on first token
                choices = Counter({k: v for k, v in self.unigrams.items() if k != self._EOS})
                if not choices:
                    break
                nxt = self._sample(choices, temperature, rng)

            if nxt == self._EOS:
                break
            generated.append(nxt)
            history.append(nxt)
            if nxt in ("।", "。", "?", "!", "？", "！") and len(generated) >= len(prompt_toks) + 3:
                break

        return self._detokenize(generated)

    def save(self) -> str:
        os.makedirs(os.path.dirname(self.model_path) or ".", exist_ok=True)
        payload = {
            "model_type": "ngram_trigram_backoff",
            "trained_at": self.trained_at,
            "trained_sentences": self.trained_sentences,
            "total_tokens": self.total_tokens,
            "unigrams": dict(self.unigrams),
            "bigrams": {k: dict(v) for k, v in self.bigrams.items()},
            "trigrams": {k: dict(v) for k, v in self.trigrams.items()},
        }
        with open(self.model_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False)
        return self.model_path

    def load(self) -> bool:
        if not os.path.exists(self.model_path):
            return False
        try:
            with open(self.model_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            self.trained_at = str(data.get("trained_at", ""))
            self.trained_sentences = int(data.get("trained_sentences", 0))
            self.total_tokens = int(data.get("total_tokens", 0))
            self.unigrams = Counter(data.get("unigrams", {}))
            self.bigrams = defaultdict(Counter, {k: Counter(v) for k, v in data.get("bigrams", {}).items()})
            self.trigrams = defaultdict(Counter, {k: Counter(v) for k, v in data.get("trigrams", {}).items()})
            return self.total_tokens > 0
        except (OSError, json.JSONDecodeError, ValueError):
            return False
