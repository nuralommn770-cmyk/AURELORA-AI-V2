"""Auto offline/online hybrid network manager (pure Python stdlib, safe fallback)."""

from __future__ import annotations

import json
import os
import socket
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, Optional


class NetworkManager:
    """Detects internet availability and enables safe online lookup when connected."""

    def __init__(
        self,
        mode: str = "auto",
        timeout: float = 2.0,
        allow_online_lookup: bool = True,
    ) -> None:
        self.mode = mode if mode in ("auto", "offline", "online") else "auto"
        self.timeout = float(timeout)
        self.allow_online_lookup = bool(allow_online_lookup)

    def set_mode(self, mode: str) -> bool:
        m = mode.strip().lower()
        if m not in ("auto", "offline", "online"):
            return False
        self.mode = m
        return True

    def is_online(self) -> bool:
        """Checks basic TCP connectivity without sending user data."""
        try:
            with socket.create_connection(("8.8.8.8", 53), timeout=min(self.timeout, 1.5)):
                return True
        except OSError:
            return False

    def active_state(self) -> str:
        if self.mode == "offline":
            return "offline"
        online_now = self.is_online()
        if self.mode == "online":
            return "online" if online_now else "offline (no internet)"
        return "online" if online_now else "offline"

    def should_use_online(self) -> bool:
        if not self.allow_online_lookup or self.mode == "offline":
            return False
        return self.is_online()

    def fetch_wikipedia_summary(self, query: str, language: str = "en") -> Dict[str, object]:
        """Queries Wikipedia public REST summary API (no API key required) when online."""
        clean = query.strip()
        if not clean:
            return {"ok": False, "error": "Empty query."}
        lang_sub = language if language in ("bn", "en", "zh") else "en"
        encoded = urllib.parse.quote(clean.replace(" ", "_"), safe="")
        url = f"https://{lang_sub}.wikipedia.org/api/rest_v1/page/summary/{encoded}"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "AURELORA-AI/1.6 (offline-first personal assistant)"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            extract = str(data.get("extract", "")).strip()
            if not extract:
                return {"ok": False, "error": "No summary available."}
            return {
                "ok": True,
                "title": str(data.get("title", clean)),
                "summary": extract,
                "url": str(data.get("content_urls", {}).get("desktop", {}).get("page", "")),
                "source": f"Wikipedia ({lang_sub})",
            }
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            return {"ok": False, "error": f"Online lookup unavailable: {exc}"}


    def fetch_weather(self, city: str = "Khulna") -> Dict[str, object]:
        """Fetches live weather via Open-Meteo public API (no API key required)."""
        clean_city = city.strip() or "Khulna"
        geo_url = (
            "https://geocoding-api.open-meteo.com/v1/search?count=1&language=en&name="
            + urllib.parse.quote(clean_city)
        )
        req_geo = urllib.request.Request(geo_url, headers={"User-Agent": "AURELORA-AI/1.8"})
        try:
            with urllib.request.urlopen(req_geo, timeout=self.timeout) as resp:
                geo = json.loads(resp.read().decode("utf-8"))
            results = geo.get("results") or []
            if not results:
                return {"ok": False, "error": f"City not found: {clean_city}"}
            loc = results[0]
            lat, lon = loc["latitude"], loc["longitude"]
            resolved_name = f"{loc.get('name', clean_city)}, {loc.get('country', '')}".strip(", ")

            w_url = (
                f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
            )
            req_w = urllib.request.Request(w_url, headers={"User-Agent": "AURELORA-AI/1.8"})
            with urllib.request.urlopen(req_w, timeout=self.timeout) as resp:
                wd = json.loads(resp.read().decode("utf-8"))
            cur = wd.get("current", {})
            return {
                "ok": True,
                "city": resolved_name,
                "temperature_c": cur.get("temperature_2m"),
                "humidity_pct": cur.get("relative_humidity_2m"),
                "wind_kmh": cur.get("wind_speed_10m"),
                "source": "Open-Meteo",
            }
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, KeyError) as exc:
            return {"ok": False, "error": f"Weather unavailable: {exc}"}

    def api_keys_status(self) -> Dict[str, bool]:
        """Reports whether optional cloud AI keys are configured via env vars (never prints secrets)."""
        return {
            "llm_api_key_set": bool(os.environ.get("AURELORA_LLM_API_KEY")),
            "image_api_key_set": bool(os.environ.get("AURELORA_IMAGE_API_KEY")),
        }

    def status_summary(self) -> Dict[str, object]:
        state = self.active_state()
        return {
            "configured_mode": self.mode,
            "active_state": state,
            "online_lookup_enabled": self.allow_online_lookup,
            "optional_apis": self.api_keys_status(),
        }
