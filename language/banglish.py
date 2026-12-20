"""Romanized Bangla (Banglish) normalizer & phrase-to-command/intent mapper."""

from __future__ import annotations

import re
from typing import Optional


class BanglishNormalizer:
    """Translates common Banglish phrases into canonical Bangla/English forms for AURELORA."""

    _EXACT_MAP = {
        "bhalo acho": "তুমি কেমন আছো",
        "valo acho": "তুমি কেমন আছো",
        "kemon acho": "তুমি কেমন আছো",
        "tumi ke": "তুমি কে",
        "tomar nam ki": "তোমার নাম কী",
        "tumar nam ki": "তোমার নাম কী",
        "ajker tarikh": "আজকের তারিখ কত",
        "ajke ki bar": "আজকের তারিখ কত",
        "tarikh koto": "আজকের তারিখ কত",
        "somoy koto": "সময় কত",
        "shomoy koto": "সময় কত",
        "ekhon koyta baje": "সময় কত",
        "abohawa kemon": "আবহাওয়া কেমন",
        "ajker abohawa": "আবহাওয়া কেমন",
        "ajker weather kemon": "আবহাওয়া কেমন",
        "battery koto": "battery status",
        "charge koto": "battery status",
        "torch on koro": "torch on",
        "torch off koro": "torch off",
        "torch chalu koro": "torch on",
        "torch bondho koro": "torch off",
        "vibrate koro": "vibrate",
        "backup nao": "backup now",
        "backup dekhao": "list backups",
        "profile dekhao": "show profile",
        "reminder dekhao": "show reminders",
        "contact dekhao": "show contacts",
        "status dekhao": "show status",
        "net check koro": "check network",
        "offline mode": "offline mode",
        "online mode": "online mode",
        "auto mode": "auto mode",
        "voice on koro": "voice on",
        "voice off koro": "voice off",
        "voice chalu koro": "voice on",
        "voice bondho koro": "voice off",
        "assistant mode on koro": "assistant mode on",
        "assistant mode chalu koro": "assistant mode on",
        "assistant mode off koro": "assistant mode off",
        "assistant mode bondho koro": "assistant mode off",
        "ki ki korte paro": "what can you do",
        "abar bolo": "again",
        "aro bolo": "more",
        "clipboard poro": "read clipboard",
    }

    def normalize(self, text: str) -> Optional[str]:
        cleaned = text.strip().rstrip(".!?।")
        if not cleaned or cleaned.startswith("/"):
            return None
        lower = cleaned.lower()

        if lower in self._EXACT_MAP:
            return self._EXACT_MAP[lower]

        m_name = re.match(r"^amar\s+nam\s+(.+)$", cleaned, re.IGNORECASE)
        if m_name:
            return f"/set-name {m_name.group(1).strip()}"

        m_rem = re.match(r"^reminder\s+dao\s+(.+)$", cleaned, re.IGNORECASE)
        if m_rem:
            return f"/remind {m_rem.group(1).strip()}"

        m_vol = re.match(r"^volume\s+(\d{1,3})\s*(?:koro)?$", lower)
        if m_vol:
            return f"set volume to {m_vol.group(1)}"

        m_bright = re.match(r"^brightness\s+(\d{1,3})\s*(?:koro)?$", lower)
        if m_bright:
            return f"brightness {m_bright.group(1)}"

        m_weather = re.match(r"^(.+?)(?:er|r)?\s+(?:abohawa|weather)\s*(?:kemon)?$", lower)
        if m_weather:
            city = m_weather.group(1).strip()
            if city and city not in ("ajker", "ajke", "ekhon"):
                return f"/weather {city}"

        m_copy = re.match(r"^copy\s+koro\s+(.+)$", cleaned, re.IGNORECASE)
        if m_copy:
            return f"copy {m_copy.group(1).strip()}"

        m_timer = re.match(r"^timer\s+(\d+)\s*(s|sec|second|seconds|m|min|minute|minutes)?$", lower)
        if m_timer:
            qty = m_timer.group(1)
            unit = m_timer.group(2) or "s"
            return f"/timer {qty}{unit[0]}"

        return None
