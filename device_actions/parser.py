"""Bilingual (Bangla + English) device-action command parser and slot extractor."""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

from device_actions.termux_actions import APP_PACKAGES, SETTINGS_INTENTS


class DeviceActionParser:
    """Extracts structured phone actions (call, SMS, torch, volume, open app/settings)."""

    _CALL_EN = re.compile(r"^(?:call|dial|phone)\s+(.+)$", re.IGNORECASE)
    _CALL_BN = re.compile(r"^(.+?)(?:কে|রে)?\s*(?:কল|ফোন)\s*(?:দাও|করো|লাগাও)$")

    _SMS_EN = re.compile(
        r"^(?:send\s+(?:an?\s+)?(?:sms|message|text)\s+to|message|text)\s+([^\s]+(?:\s+[^\s]+)?)\s+(?:saying|that|:)\s*(.+)$",
        re.IGNORECASE,
    )
    _SMS_BN = re.compile(r"^(.+?)কে\s*(?:মেসেজ|এসএমএস)\s*(?:পাঠাও|দাও|লিখো)\s*:?\s*(.+)$")

    _TORCH_ON = re.compile(r"\b(torch on|flashlight on|turn on torch|turn on flashlight)\b|টর্চ\s*(চালু|অন)|ফ্ল্যাশ\s*(চালু|অন)", re.IGNORECASE)
    _TORCH_OFF = re.compile(r"\b(torch off|flashlight off|turn off torch|turn off flashlight)\b|টর্চ\s*(বন্ধ|অফ)|ফ্ল্যাশ\s*(বন্ধ|অফ)", re.IGNORECASE)

    _VOL_RE = re.compile(r"(?:volume|ভলিউম|সাউন্ড)[^\d]*(\d{1,3})", re.IGNORECASE)
    _OPEN_EN = re.compile(r"^(?:open|launch|start)\s+(.+)$", re.IGNORECASE)
    _OPEN_BN = re.compile(r"^(.+?)\s*(?:খোলো|ওপেন করো|চালু করো)$")
    _READ_SMS = re.compile(r"\b(read\s+(?:my\s+)?(?:sms|messages?)|check\s+(?:my\s+)?messages?)\b|মেসেজ\s*পড়ো|মেসেজ\s*দেখাও", re.IGNORECASE)
    _BATTERY = re.compile(r"\b(battery(?:\s+status|\s+level)?|check\s+battery)\b|ব্যাটারি\s*(?:কত|চার্জ|স্ট্যাটাস|অবস্থা|দেখাও)", re.IGNORECASE)
    _VIBRATE = re.compile(r"\b(vibrate(?:\s+phone)?)\b|ভাইব্রেট\s*(?:করো|দাও)?", re.IGNORECASE)
    _BRIGHT_RE = re.compile(r"(?:brightness|ব্রাইটনেস|আলো)[^\d]*(\d{1,3})", re.IGNORECASE)
    _CLIP_GET = re.compile(r"\b(read\s+clipboard|get\s+clipboard|show\s+clipboard)\b|ক্লিপবোর্ড\s*(?:পড়ো|দেখাও|কী\s+আছে)", re.IGNORECASE)
    _CLIP_SET_EN = re.compile(r"^(?:copy|copy\s+to\s+clipboard)\s*:?\s*(.+)$", re.IGNORECASE)
    _CLIP_SET_BN = re.compile(r"^(?:কপি\s+করো|ক্লিপবোর্ডে\s+(?:রাখো|কপি\s+করো))\s*:?\s*(.+)$")

    def parse(self, text: str) -> Optional[Dict[str, Any]]:
        cleaned = text.strip().rstrip(".!?।")
        if not cleaned:
            return None

        # 1. Torch / Flashlight
        if self._TORCH_ON.search(cleaned):
            return {"action": "torch", "on": True, "requires_confirmation": False}
        if self._TORCH_OFF.search(cleaned):
            return {"action": "torch", "on": False, "requires_confirmation": False}

        # 2. Read SMS
        if self._READ_SMS.search(cleaned):
            return {"action": "read_sms", "limit": 3, "requires_confirmation": False}

        # 2b. Battery, Vibrate, Brightness, Clipboard
        if self._BATTERY.search(cleaned):
            return {"action": "battery", "requires_confirmation": False}
        if self._VIBRATE.search(cleaned):
            return {"action": "vibrate", "duration_ms": 400, "requires_confirmation": False}
        m_bright = self._BRIGHT_RE.search(cleaned)
        if m_bright:
            lvl = max(0, min(100, int(m_bright.group(1))))
            return {"action": "brightness", "level": lvl, "requires_confirmation": False}
        if self._CLIP_GET.search(cleaned):
            return {"action": "clipboard_get", "requires_confirmation": False}
        m_clip = self._CLIP_SET_EN.match(cleaned) or self._CLIP_SET_BN.match(cleaned)
        if m_clip:
            return {"action": "clipboard_set", "text": m_clip.group(1).strip(), "requires_confirmation": False}

        # 3. Volume
        m_vol = self._VOL_RE.search(cleaned)
        if m_vol:
            lvl = max(0, min(100, int(m_vol.group(1))))
            return {"action": "volume", "level": lvl, "requires_confirmation": False}

        # 4. SMS (MUST require confirmation)
        m_sms = self._SMS_EN.match(cleaned) or self._SMS_BN.match(cleaned)
        if m_sms:
            target = m_sms.group(1).strip()
            msg = m_sms.group(2).strip()
            return {"action": "sms", "target_query": target, "message": msg, "requires_confirmation": True}

        # 5. Call (MUST require confirmation)
        m_call = self._CALL_EN.match(cleaned) or self._CALL_BN.match(cleaned)
        if m_call:
            target = m_call.group(1).strip()
            if target:
                return {"action": "call", "target_query": target, "requires_confirmation": True}

        # 6. Open settings or app
        m_open = self._OPEN_EN.match(cleaned) or self._OPEN_BN.match(cleaned)
        if m_open:
            target = m_open.group(1).strip().lower()
            if target.endswith(" settings"):
                key = target.replace(" settings", "").strip()
                return {"action": "open_settings", "setting": key, "requires_confirmation": False}
            if target in SETTINGS_INTENTS:
                return {"action": "open_settings", "setting": target, "requires_confirmation": False}
            if target in APP_PACKAGES:
                return {"action": "open_app", "app": target, "requires_confirmation": False}

        return None
