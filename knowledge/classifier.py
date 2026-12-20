"""Rule-based topic classifier for knowledge storage and retrieval."""

from __future__ import annotations

from typing import Dict, List


class TopicClassifier:
    """Classifies text into AURELORA knowledge categories."""

    _CATEGORIES: Dict[str, List[str]] = {
        "programming": ["python", "code", "programming", "algorithm", "function", "loop", "variable", "কোড", "পাইথন", "প্রোগ্রামিং", "编程", "代码"],
        "artificial_intelligence": ["ai", "artificial intelligence", "neural network", "machine learning", "tokenizer", "কৃত্রিম বুদ্ধিমত্তা", "এআই", "人工智能", "神经网络"],
        "mathematics": ["math", "algebra", "geometry", "equation", "triangle", "circle", "percentage", "গণিত", "বীজগণিত", "জ্যামিতি", "数学", "方程"],
        "science": ["physics", "chemistry", "biology", "gravity", "water", "atom", "planet", "earth", "বিজ্ঞান", "পৃথিবী", "পানি", "পদার্থ", "科学", "物理"],
        "languages": ["bangla", "bengali", "english", "chinese", "grammar", "language", "বাংলা", "ইংরেজি", "চীনা", "ব্যাকরণ", "语言", "中文"],
        "history": ["history", "war", "independence", "ancient", "ইতিহাস", "স্বাধীনতা", "历史"],
        "geography": ["capital", "country", "river", "continent", "dhaka", "bangladesh", "china", "রাজধানী", "দেশ", "নদী", "বাংলাদেশ", "ঢাকা", "地理", "国家"],
    }

    def classify(self, text: str) -> str:
        lowered = text.lower()
        scores: Dict[str, int] = {}
        for category, keywords in self._CATEGORIES.items():
            scores[category] = sum(1 for kw in keywords if kw in lowered)
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "general_knowledge"
