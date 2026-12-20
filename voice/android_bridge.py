"""Lazy pyjnius bridge for native Android TTS/Intent actions (used inside future APK builds).

Safely does nothing in Termux/desktop environments where pyjnius is absent.
"""

from __future__ import annotations

from typing import Dict


class AndroidNativeBridge:
    """Provides native Android hooks when running inside a packaged Kivy APK."""

    def __init__(self) -> None:
        self._available = False
        self._tts = None
        try:
            import jnius  # noqa: F401
            self._available = True
        except ImportError:
            self._available = False

    def is_available(self) -> bool:
        return self._available

    def dial_number(self, number: str) -> Dict[str, object]:
        if not self._available:
            return {"ok": False, "reason": "not_running_in_apk"}
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(Intent.ACTION_DIAL)
            intent.setData(Uri.parse(f"tel:{number}"))
            PythonActivity.mActivity.startActivity(intent)
            return {"ok": True}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    def open_app_package(self, package_name: str) -> Dict[str, object]:
        if not self._available:
            return {"ok": False, "reason": "not_running_in_apk"}
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            pm = PythonActivity.mActivity.getPackageManager()
            intent = pm.getLaunchIntentForPackage(package_name)
            if intent is None:
                return {"ok": False, "error": f"App not installed: {package_name}"}
            PythonActivity.mActivity.startActivity(intent)
            return {"ok": True}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}
