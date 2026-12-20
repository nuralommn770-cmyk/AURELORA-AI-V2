"""Local time, date, non-blocking countdown timer, and Termux notification helper."""

from __future__ import annotations

import shutil
import subprocess
import threading
from datetime import datetime
from typing import Callable, Dict, Optional


_BN_DAYS = {
    "Monday": "সোমবার",
    "Tuesday": "মঙ্গলবার",
    "Wednesday": "বুধবার",
    "Thursday": "বৃহস্পতিবার",
    "Friday": "শুক্রবার",
    "Saturday": "শনিবার",
    "Sunday": "রবিবার",
}


class ClockTools:
    """Provides local time/date, background timers, and optional Termux notifications."""

    def __init__(self, dry_run: bool = False) -> None:
        self.dry_run = dry_run
        self._active_timers: list[threading.Timer] = []

    def current_time_str(self, lang: str = "bn") -> str:
        now = datetime.now()
        t_str = now.strftime("%I:%M %p")
        if lang == "bn":
            return f"এখন সময়: {t_str}"
        if lang == "zh":
            return f"现在时间：{now.strftime('%H:%M')}"
        return f"Current time: {t_str}"

    def current_date_str(self, lang: str = "bn") -> str:
        now = datetime.now()
        day_en = now.strftime("%A")
        d_str = now.strftime("%d %B %Y")
        if lang == "bn":
            day_bn = _BN_DAYS.get(day_en, day_en)
            return f"আজকের তারিখ: {d_str} ({day_bn})"
        if lang == "zh":
            return f"今天是：{now.strftime('%Y-%m-%d')} ({day_en})"
        return f"Today's date: {day_en}, {d_str}"

    def notify(self, title: str, content: str) -> Dict[str, object]:
        cmd = ["termux-notification", "--title", title, "--content", content]
        if self.dry_run:
            return {"ok": True, "dry_run": True, "command": cmd}
        if shutil.which("termux-notification") is None:
            return {"ok": False, "error": "termux-notification not installed (install Termux:API)."}
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=10, check=False)
            return {"ok": proc.returncode == 0}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    def start_timer(
        self,
        seconds: float,
        label: str = "AURELORA Timer",
        on_done: Optional[Callable[[str], None]] = None,
    ) -> Dict[str, object]:
        secs = max(0.05, min(float(seconds), 86400.0))

        def _fire() -> None:
            msg = f"Timer finished: {label}"
            self.notify("AURELORA AI Timer", msg)
            if on_done:
                on_done(msg)

        timer = threading.Timer(secs, _fire)
        timer.daemon = True
        timer.start()
        self._active_timers.append(timer)
        return {"ok": True, "seconds": secs, "label": label}

    def cancel_all(self) -> int:
        count = 0
        for t in self._active_timers:
            if t.is_alive():
                t.cancel()
                count += 1
        self._active_timers.clear()
        return count
