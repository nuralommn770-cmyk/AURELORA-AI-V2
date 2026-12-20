"""Phase 10: Experimental Pure-Python Character-Level Neural Language Model.

A minimal bigram softmax neural model (embedding/logit matrix trained with
cross-entropy gradient descent) that genuinely learns next-character probabilities
from scratch on a 4 GB RAM Android phone with zero external ML libraries.
Note: This is an educational neural experiment, NOT a general-purpose LLM.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List


def _softmax(logits: List[float]) -> List[float]:
    m = max(logits)
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps) or 1.0
    return [e / s for e in exps]


class TinyCharNeuralLM:
    """Single-layer neural character-level language model trained via SGD."""

    def __init__(self, seed: int = 42) -> None:
        self.rng = random.Random(seed)
        self.chars: List[str] = []
        self.stoi: Dict[str, int] = {}
        self.itos: Dict[int, str] = {}
        self.weights: List[List[float]] = []

    def _build_vocab(self, text: str) -> None:
        self.chars = sorted(set(text))
        self.stoi = {ch: i for i, ch in enumerate(self.chars)}
        self.itos = {i: ch for i, ch in enumerate(self.chars)}
        v = len(self.chars)
        self.weights = [[self.rng.uniform(-0.1, 0.1) for _ in range(v)] for _ in range(v)]

    def train(self, text: str, epochs: int = 25, learning_rate: float = 0.25) -> Dict[str, object]:
        cleaned = text.strip()
        if len(cleaned) < 4:
            return {"ok": False, "error": "Need at least 4 characters to train."}
        if not self.chars:
            self._build_vocab(cleaned)
        indices = [self.stoi[ch] for ch in cleaned if ch in self.stoi]
        v = len(self.chars)
        initial_loss = 0.0
        final_loss = 0.0

        for epoch in range(epochs):
            total_loss = 0.0
            pairs = len(indices) - 1
            for i in range(pairs):
                x, y = indices[i], indices[i + 1]
                probs = _softmax(self.weights[x])
                total_loss += -math.log(max(probs[y], 1e-12))
                # Gradient of cross-entropy + softmax: p - one_hot(y)
                row = self.weights[x]
                for j in range(v):
                    grad = probs[j] - (1.0 if j == y else 0.0)
                    row[j] -= learning_rate * grad
            avg_loss = total_loss / max(pairs, 1)
            if epoch == 0:
                initial_loss = avg_loss
            final_loss = avg_loss

        return {
            "ok": True,
            "vocab_size": v,
            "epochs": epochs,
            "initial_loss": round(initial_loss, 4),
            "final_loss": round(final_loss, 4),
        }

    def generate(self, start_char: str, length: int = 25) -> str:
        if not self.chars:
            return ""
        idx = self.stoi.get(start_char, 0)
        out = [self.itos[idx]]
        for _ in range(length):
            probs = _softmax(self.weights[idx])
            r = self.rng.random()
            acc = 0.0
            nxt = idx
            for j, p in enumerate(probs):
                acc += p
                if r <= acc:
                    nxt = j
                    break
            out.append(self.itos[nxt])
            idx = nxt
        return "".join(out)


def run_char_lm_demo() -> Dict[str, object]:
    """Quick self-contained neural text-generation training demo."""
    corpus = (
        "aurelora ai is calm and intelligent. "
        "aurelora learns from data and code. "
        "intelligence with purpose. "
        "born from code and built through knowledge. "
    )
    model = TinyCharNeuralLM(seed=42)
    stats = model.train(corpus, epochs=40, learning_rate=0.35)
    sample = model.generate("a", length=36)
    return {
        "note": "Experimental tiny character-level neural LM (not a full LLM)",
        "stats": stats,
        "sample": sample,
    }
