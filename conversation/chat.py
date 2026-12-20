"""Conversation coordinator helpers."""

from __future__ import annotations

from typing import Dict

from conversation.context_handler import ContextHandler
from conversation.response import ResponseFormatter
from conversation.unknown_handler import UnknownHandler


class ChatEngine:
    """Groups greeting, farewell, identity, follow-up, and unknown handlers."""

    def __init__(self, identity_cfg: Dict[str, object]) -> None:
        self.identity_cfg = identity_cfg
        self.context_handler = ContextHandler()
        self.formatter = ResponseFormatter()
        self.unknown = UnknownHandler()

    def greeting(self, language: str) -> str:
        return self.formatter.format_greeting(language)

    def farewell(self, language: str) -> str:
        return self.formatter.format_farewell(language)

    def identity(self, language: str) -> str:
        return self.formatter.format_identity(self.identity_cfg, language)

    def unknown_response(self, language: str) -> str:
        return self.unknown.respond(language)
