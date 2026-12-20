"""Termux speech-to-text adapter (optional Phase 11 module)."""

from __future__ import annotations

import shutil
import subprocess
from typing import Dict


class SpeechInput:
    """Wraps termux-speech-to-text when Termux:API is installed."""

    def is_available(self) -> bool:
        return shutil.which("termux-speech-to-text") is not None

    def listen(self) -> Dict[str, object]:
        if not self.is_available():
            return {"ok": False, "error": "termux-speech-to-text is not installed."}
        try:
            proc = subprocess.run(
                ["termux-speech-to-text"],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            text = (proc.stdout or "").strip()
            return {"ok": bool(text), "text": text}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}
