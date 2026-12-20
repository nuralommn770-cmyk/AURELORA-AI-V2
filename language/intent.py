"""Rule-based and trained-model intent detector for AURELORA AI."""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional, Tuple


class IntentDetector:
    """Combines transparent rules with an optional self-trained Naive Bayes model."""

    _RULES: List[Tuple[str, List[str]]] = [
        ("greeting", ["hello", "hi", "hey", "salam", "assalamu", "হ্যালো", "হাই", "সালাম", "নমস্কার", "你好", "您好"]),
        ("farewell", ["bye", "goodbye", "exit", "quit", "বিদায়", "বিদায়", "আলবিদা", "বাই", "再见", "拜拜"]),
        ("identity", ["who are you", "your name", "what is aurelora", "তুমি কে", "তোমার নাম", "নিজের পরিচয়", "你是谁", "你叫什么"]),
        ("memory_save", ["remember that", "remember my", "save memory", "মনে রাখো", "মনে রেখ", "স্মৃতিতে রাখো", "记住"]),
        ("memory_recall", ["what do you remember", "my memory", "recall", "কী মনে আছে", "আমার সম্পর্কে", "তুমি কি জানো", "你记得"]),
        ("memory_delete", ["forget that", "delete memory", "clear memory", "ভুলে যাও", "স্মৃতি মুছে", "忘记"]),
        ("translation", ["translate", "in bangla", "in english", "in chinese", "অনুবাদ", "বাংলায়", "ইংরেজিতে", "চীনা ভাষায়", "翻译"]),
        ("coding", ["python code", "syntax", "debug", "error in code", "explain code", "def ", "for ", "if ", "কোড", "পাইথন", "এরর", "代码", "编程"]),
        ("math", ["calculate", "solve", "plus", "minus", "percent", "area of", "mean of", "average of", "sqrt", "যোগ", "বিয়োগ", "গুণ", "ভাগ", "শতকরা", "হিসাব", "সমাধান", "计算", "求"]),
        ("reasoning", ["if ", "therefore", "implies", "logic", "contradiction", "compare", "যদি ", "তাহলে", "যুক্তি", "যৌক্তিক", "如果", "那么"]),
        ("learning_status", ["train model", "learning report", "dataset stats", "ট্রেন করো", "শেখার রিপোর্ট", "训练"]),
    ]

    _MATH_EXPR_RE = re.compile(r"^\s*[\d০-৯\.\s+\-*/()^%]+\s*$")

    def __init__(self, ml_classifier: Optional[Callable[[str], Tuple[str, float]]] = None) -> None:
        self.ml_classifier = ml_classifier

    def detect(self, text: str, language: str = "en") -> Dict[str, Any]:
        lowered = text.lower().strip()

        if lowered.startswith("/"):
            return {"intent": "command", "confidence": 1.0, "method": "rule"}

        if self._MATH_EXPR_RE.match(lowered) and any(op in lowered for op in "+-*/^%"):
            return {"intent": "math", "confidence": 0.96, "method": "pattern"}

        # Check explicit variable-assignment reasoning pattern (e.g., "If A = 10 and B = 20, calculate A + B")
        if re.search(r"\b[A-Za-z]\s*=\s*-?\d+", text) and any(op in text for op in "+-*/"):
            return {"intent": "reasoning", "confidence": 0.92, "method": "pattern"}

        # Rule keyword matching
        for intent, cues in self._RULES:
            for cue in cues:
                if cue in lowered:
                    return {"intent": intent, "confidence": 0.88, "method": "rule"}

        # Optional self-trained classifier fallback
        if self.ml_classifier is not None:
            ml_intent, ml_conf = self.ml_classifier(text)
            if ml_conf >= 0.45:
                return {"intent": ml_intent, "confidence": round(ml_conf, 3), "method": "self_trained_nb"}

        # Generic question fallback -> knowledge query
        if "?" in text or "？" in text or any(w in lowered for w in ["what ", "who ", "explain ", "কি", "কী", "什么"]):
            return {"intent": "knowledge_query", "confidence": 0.65, "method": "heuristic"}

        return {"intent": "unknown", "confidence": 0.25, "method": "fallback"}
