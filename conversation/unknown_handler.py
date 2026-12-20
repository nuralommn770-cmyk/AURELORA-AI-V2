"""Honest handler for unknown or low-confidence queries."""

from __future__ import annotations


class UnknownHandler:
    """Ensures AURELORA never pretends to understand what it does not know."""

    def respond(self, language: str = "en") -> str:
        if language == "bn":
            return (
                "আমি এখনই এই প্রশ্নটির নিশ্চিত উত্তর জানি না। "
                "তুমি চাইলে /remember দিয়ে তথ্যটি আমাকে মনে রাখতে বলতে পারো, "
                "অথবা datasets/ ফোল্ডারে নতুন উদাহরণ যোগ করে আমাকে শিখাতে পারো।"
            )
        if language == "zh":
            return "我目前还不确定这个问题的答案。你可以先用 /remember 保存相关知识，或在 datasets/ 中添加训练数据。"
        return (
            "I don't have a verified answer for that yet, and I won't guess. "
            "You can teach me with /remember or add validated examples to datasets/."
        )
