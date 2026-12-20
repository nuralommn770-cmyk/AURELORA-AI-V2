"""Optional Termux:API wake-word polling loop (not a native DSP hotword engine)."""

from __future__ import annotations

import time
from typing import Any


def run_wake_listener(controller: Any, max_cycles: int = 0, sleep_seconds: float = 1.0) -> str:
    """Polls Termux:API STT for 'hey aurelora' / 'হেই অরেলোরা' and runs the spoken command."""
    if not controller.voice_in.is_available():
        return (
            "Wake-word listener requires Termux:API (pkg install termux-api). "
            "Note: This uses battery-friendly STT polling, not a native DSP hotword engine."
        )

    print("Wake-word listener started. Say 'হেই অরেলোরা ...' or 'hey aurelora ...' (Ctrl+C to stop).")
    cycle = 0
    try:
        while max_cycles <= 0 or cycle < max_cycles:
            cycle += 1
            heard = controller.voice_in.listen()
            if heard.get("ok"):
                raw = str(heard.get("text", "")).strip()
                woke, rest = controller.voice_out.strip_wake_word(raw)
                if woke:
                    cmd = rest or "hello"
                    res = controller.process_input(cmd)
                    print(f"[Wake] {raw}\n[AURELORA] {res['response']}")
                    if controller.voice_out.enabled:
                        controller.voice_out.speak(res["response"], language=res["language"])
            time.sleep(max(0.2, sleep_seconds))
    except KeyboardInterrupt:
        pass
    return "Wake-word listener stopped."
