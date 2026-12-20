"""Termux text-to-speech adapter with female-oriented voice configuration."""

from __future__ import annotations

import shutil
import subprocess
from typing import Dict


class SpeechOutput:
    """Wraps termux-tts-speak when Termux:API is installed."""

    _LANG_CODES = {
        "bn": "bn-BD",
        "en": "en-US",
        "zh": "zh-CN",
    }

    def __init__(self, pitch: float = 1.1, rate: float = 0.95, enabled: bool = False) -> None:
        self.pitch = pitch
        self.rate = rate
        self.enabled = enabled
        self.profile_name = "normal"

    def is_available(self) -> bool:
        return shutil.which("termux-tts-speak") is not None

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)

    def speak(self, text: str, language: str = "bn") -> Dict[str, object]:
        if not self.enabled:
            return {"ok": False, "reason": "voice_disabled"}
        if not self.is_available():
            return {"ok": False, "reason": "termux_tts_not_installed"}
        lang_code = self._LANG_CODES.get(language, "en-US")
        try:
            subprocess.run(
                [
                    "termux-tts-speak",
                    "-l", lang_code,
                    "-p", str(self.pitch),
                    "-r", str(self.rate),
                    text,
                ],
                capture_output=True,
                text=True,
                timeout=25,
                check=False,
            )
            return {"ok": True, "lang": lang_code}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "reason": str(exc)}

    _PROFILES = {
        "normal": (1.1, 0.95),
        "calm": (1.0, 0.85),
        "fast": (1.1, 1.15),
        "clear": (1.05, 0.90),
    }

    _WAKE_WORDS = ("hey aurelora", "হেই অরেলোরা", "অরেলোরা", "aurelora")

    def list_profiles(self) -> list[str]:
        return list(self._PROFILES.keys())

    def set_profile(self, name: str) -> bool:
        key = name.strip().lower()
        if key not in self._PROFILES:
            return False
        self.pitch, self.rate = self._PROFILES[key]
        self.profile_name = key
        return True

    @classmethod
    def strip_wake_word(cls, text: str) -> tuple[bool, str]:
        cleaned = text.strip()
        lower = cleaned.lower()
        for ww in cls._WAKE_WORDS:
            if lower.startswith(ww):
                rest = cleaned[len(ww):].lstrip(" ,:;!?।-")
                return True, rest
        return False, cleaned
