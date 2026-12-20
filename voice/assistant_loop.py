"""Hands-free Termux voice assistant loop (uses Termux:API STT + TTS)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.controller import AureloraController


def run_voice_loop(controller: "AureloraController", max_turns: int = 20) -> str:
    """Listens via microphone, processes input, and speaks replies back."""
    if not controller.voice_in.is_available():
        return (
            "Voice input requires Termux:API. Install the Termux:API Android app and run: "
            "pkg install termux-api"
        )
    controller.voice_out.set_enabled(True)
    for _ in range(max_turns):
        heard = controller.voice_in.listen()
        if not heard.get("ok"):
            return f"Could not capture voice: {heard.get('error', 'no speech detected')}"
        text = str(heard.get("text", "")).strip()
        if not text:
            continue
        res = controller.process_input(text)
        print(f"You (voice)> {text}")
        print(f"AURELORA [{res['epistemic_status']}]> {res['response']}")
        controller.voice_out.speak(res["response"], language=res["language"])
        if res.get("should_exit"):
            return "Voice session ended."
    return "Voice session limit reached."
