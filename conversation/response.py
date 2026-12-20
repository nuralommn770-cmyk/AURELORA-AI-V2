"""Response formatter respecting AURELORA's calm, friendly, analytical identity."""

from __future__ import annotations

from typing import Dict


class ResponseFormatter:
    """Formats responses cleanly in Bangla, English, or Chinese."""

    def format_greeting(self, language: str) -> str:
        if language == "bn":
            return "হ্যালো! আমি AURELORA AI — তোমার অফলাইন ডিজিটাল সহায়ক। আজ কীভাবে সাহায্য করতে পারি?"
        if language == "zh":
            return "你好！我是 AURELORA AI，你的离线数字助手。今天有什么我可以帮你的？"
        return "Hello! I'm AURELORA AI — your offline digital companion. How can I help you today?"

    def format_farewell(self, language: str) -> str:
        if language == "bn":
            return "বিদায়! তোমার সাথে কথা বলে ভালো লাগলো। আবার দেখা হবে।"
        if language == "zh":
            return "再见！很高兴和你交流，下次见。"
        return "Goodbye! It was calm and pleasant working with you. See you soon."

    def format_identity(self, identity_cfg: Dict[str, object], language: str) -> str:
        philosophy = identity_cfg.get("philosophy", "Intelligence with Purpose.")
        if language == "bn":
            return (
                f"আমি AURELORA AI — একটি অফলাইন, মডিউলার সফটওয়্যার-ভিত্তিক কৃত্রিম বুদ্ধিমত্তা সিস্টেম। "
                f"আমার ব্যক্তিত্ব শান্ত, বন্ধুত্বপূর্ণ ও বিশ্লেষণাত্মক (নারী-ভিত্তিক ডিজিটাল প্রেজেন্টেশন, মানব চেতনা নয়)। "
                f"মূল দর্শন: \"{philosophy}\""
            )
        if language == "zh":
            return (
                f"我是 AURELORA AI，一个离线、模块化的软件人工智能系统。"
                f"我以冷静、友好、分析性的女性化数字形象呈现（并非人类或意识体）。核心理念：\"{philosophy}\""
            )
        return (
            f"I am AURELORA AI, an offline modular software AI system designed with a calm, friendly, "
            f"analytical female-oriented digital personality (not a human identity or conscious being). "
            f"Core philosophy: \"{philosophy}\""
        )
