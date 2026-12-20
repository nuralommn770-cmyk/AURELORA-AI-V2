"""Termux:API and Android Intent wrappers for phone actions."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any, Dict, Optional

from device_actions.contacts import ContactResolver


APP_PACKAGES: Dict[str, str] = {
    "youtube": "com.google.android.youtube",
    "ইউটিউব": "com.google.android.youtube",
    "whatsapp": "com.whatsapp",
    "হোয়াটসঅ্যাপ": "com.whatsapp",
    "chrome": "com.android.chrome",
    "ক্রোম": "com.android.chrome",
    "camera": "com.android.camera",
    "ক্যামেরা": "com.android.camera",
    "maps": "com.google.android.apps.maps",
    "ম্যাপস": "com.google.android.apps.maps",
    "settings": "com.android.settings",
    "সেটিংস": "com.android.settings",
    "calculator": "com.google.android.calculator",
    "ক্যালকুলেটর": "com.google.android.calculator",
    "clock": "com.google.android.deskclock",
    "ঘড়ি": "com.google.android.deskclock",
    "phone": "com.google.android.dialer",
    "ডায়ালার": "com.google.android.dialer",
    "messages": "com.google.android.apps.messaging",
    "মেসেজ": "com.google.android.apps.messaging",
    "facebook": "com.facebook.katana",
    "ফেসবুক": "com.facebook.katana",
}

SETTINGS_INTENTS: Dict[str, str] = {
    "wifi": "android.settings.WIFI_SETTINGS",
    "ওয়াইফাই": "android.settings.WIFI_SETTINGS",
    "bluetooth": "android.settings.BLUETOOTH_SETTINGS",
    "ব্লুটুথ": "android.settings.BLUETOOTH_SETTINGS",
    "display": "android.settings.DISPLAY_SETTINGS",
    "sound": "android.settings.SOUND_SETTINGS",
    "battery": "android.settings.BATTERY_SAVER_SETTINGS",
    "settings": "android.settings.SETTINGS",
    "সেটিংস": "android.settings.SETTINGS",
}


class TermuxDeviceActions:
    """Executes approved Android actions safely via Termux:API or `am`/`monkey`."""

    def __init__(self, contacts: Optional[ContactResolver] = None, dry_run: bool = False) -> None:
        self.contacts = contacts or ContactResolver()
        self.dry_run = dry_run

    def _run(self, cmd: list[str], timeout: int = 15) -> Dict[str, Any]:
        if self.dry_run:
            return {"ok": True, "dry_run": True, "command": cmd}
        if shutil.which(cmd[0]) is None:
            return {
                "ok": False,
                "error": f"'{cmd[0]}' is not installed. Install Termux:API app and run: pkg install termux-api",
            }
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
            if proc.returncode == 0:
                return {"ok": True, "stdout": (proc.stdout or "").strip()}
            return {"ok": False, "error": (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    def execute(self, action: Dict[str, Any]) -> Dict[str, Any]:
        kind = action.get("action")
        if kind == "call":
            return self.call(str(action["target"]))
        if kind == "sms":
            return self.send_sms(str(action["target"]), str(action["message"]))
        if kind == "read_sms":
            return self.read_sms(int(action.get("limit", 3)))
        if kind == "torch":
            return self.set_torch(bool(action.get("on", True)))
        if kind == "volume":
            return self.set_volume(int(action.get("level", 50)))
        if kind == "open_app":
            return self.open_app(str(action["app"]))
        if kind == "open_settings":
            return self.open_settings(str(action["setting"]))
        if kind == "battery":
            return self.battery_status()
        if kind == "vibrate":
            return self.vibrate(int(action.get("duration_ms", 400)))
        if kind == "brightness":
            return self.set_brightness(int(action.get("level", 60)))
        if kind == "clipboard_get":
            return self.get_clipboard()
        if kind == "clipboard_set":
            return self.set_clipboard(str(action.get("text", "")))
        return {"ok": False, "error": f"Unsupported device action: {kind}"}

    def call(self, number: str) -> Dict[str, Any]:
        return self._run(["termux-telephony-call", number])

    def send_sms(self, number: str, message: str) -> Dict[str, Any]:
        return self._run(["termux-sms-send", "-n", number, message])

    def read_sms(self, limit: int = 3) -> Dict[str, Any]:
        res = self._run(["termux-sms-list", "-l", str(max(1, min(limit, 10)))])
        if not res["ok"] or res.get("dry_run"):
            return res
        try:
            messages = json.loads(res.get("stdout") or "[]")
            return {"ok": True, "messages": messages}
        except json.JSONDecodeError:
            return {"ok": False, "error": "Could not parse SMS list output."}

    def set_torch(self, on: bool) -> Dict[str, Any]:
        return self._run(["termux-torch", "on" if on else "off"])

    def set_volume(self, percent: int) -> Dict[str, Any]:
        clamped = max(0, min(100, int(percent)))
        # Map 0-100% to typical Android music volume steps (0-15)
        level = round((clamped / 100.0) * 15)
        return self._run(["termux-volume", "music", str(level)])

    def open_app(self, app_name: str) -> Dict[str, Any]:
        pkg = APP_PACKAGES.get(app_name.strip().lower())
        if not pkg:
            return {"ok": False, "error": f"Unknown app '{app_name}'. Supported: YouTube, WhatsApp, Chrome, Camera, Maps, Settings, Calculator, Clock, Phone, Messages, Facebook."}
        return self._run(["am", "start", "--user", "0", "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER", "-p", pkg])

    def open_settings(self, setting_name: str) -> Dict[str, Any]:
        intent = SETTINGS_INTENTS.get(setting_name.strip().lower(), "android.settings.SETTINGS")
        return self._run(["am", "start", "-a", intent])

    def battery_status(self) -> Dict[str, Any]:
        res = self._run(["termux-battery-status"])
        if not res["ok"] or res.get("dry_run"):
            return res
        try:
            data = json.loads(res.get("stdout") or "{}")
            return {"ok": True, "battery": data}
        except json.JSONDecodeError:
            return {"ok": False, "error": "Could not parse battery status output."}

    def vibrate(self, duration_ms: int = 400) -> Dict[str, Any]:
        clamped = max(100, min(3000, int(duration_ms)))
        return self._run(["termux-vibrate", "-d", str(clamped)])

    def set_brightness(self, percent: int) -> Dict[str, Any]:
        clamped = max(0, min(100, int(percent)))
        level = round((clamped / 100.0) * 255)
        return self._run(["termux-brightness", str(level)])

    def get_clipboard(self) -> Dict[str, Any]:
        res = self._run(["termux-clipboard-get"])
        if not res["ok"] or res.get("dry_run"):
            return res
        return {"ok": True, "text": res.get("stdout", "")}

    def set_clipboard(self, text: str) -> Dict[str, Any]:
        if not text:
            return {"ok": False, "error": "Nothing to copy to clipboard."}
        return self._run(["termux-clipboard-set", text])

    def capability_report(self) -> Dict[str, bool]:
        tools = {
            "tts_voice": "termux-tts-speak",
            "stt_mic": "termux-speech-to-text",
            "call": "termux-telephony-call",
            "sms": "termux-sms-send",
            "torch": "termux-torch",
            "volume": "termux-volume",
            "battery": "termux-battery-status",
            "brightness": "termux-brightness",
            "vibrate": "termux-vibrate",
            "clipboard": "termux-clipboard-get",
            "open_app": "am",
        }
        return {name: (shutil.which(cmd) is not None) for name, cmd in tools.items()}
