"""Optional opt-in Cloud LLM connector (disabled by default; no hardcoded keys)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Dict


class OptionalCloudLLM:
    """Connects to an OpenAI-compatible endpoint ONLY when user sets AURELORA_LLM_API_KEY."""

    def __init__(self, timeout: float = 12.0) -> None:
        self.timeout = float(timeout)

    def api_key(self) -> str:
        return os.environ.get("AURELORA_LLM_API_KEY", "").strip()

    def base_url(self) -> str:
        return os.environ.get("AURELORA_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")

    def model(self) -> str:
        return os.environ.get("AURELORA_LLM_MODEL", "gpt-4o-mini").strip()

    def is_configured(self) -> bool:
        return bool(self.api_key())

    def status(self) -> Dict[str, object]:
        return {
            "configured": self.is_configured(),
            "base_url": self.base_url(),
            "model": self.model() if self.is_configured() else None,
        }

    def chat(self, prompt: str, system_prompt: str = "You are AURELORA AI, a concise helpful assistant.") -> Dict[str, object]:
        key = self.api_key()
        if not key:
            return {"ok": False, "error": "Optional cloud LLM is disabled (set AURELORA_LLM_API_KEY to enable)."}

        url = f"{self.base_url()}/chat/completions"
        payload = json.dumps(
            {
                "model": self.model(),
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.6,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"].strip()
            return {"ok": True, "response": text, "model": self.model()}
        except (urllib.error.URLError, KeyError, IndexError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            return {"ok": False, "error": f"Cloud LLM request failed: {exc}"}


class OptionalCloudImage:
    """Opt-in OpenAI-compatible image generation hook (disabled unless AURELORA_IMAGE_API_KEY is set)."""

    def __init__(self, output_dir: str = "storage/generated", timeout: float = 25.0) -> None:
        self.output_dir = output_dir
        self.timeout = float(timeout)

    def api_key(self) -> str:
        return os.environ.get("AURELORA_IMAGE_API_KEY", "").strip()

    def base_url(self) -> str:
        return os.environ.get("AURELORA_IMAGE_BASE_URL", "https://api.openai.com/v1").rstrip("/")

    def model(self) -> str:
        return os.environ.get("AURELORA_IMAGE_MODEL", "gpt-image-1").strip()

    def is_configured(self) -> bool:
        return bool(self.api_key())

    def generate(self, prompt: str) -> Dict[str, object]:
        key = self.api_key()
        if not key:
            return {
                "ok": False,
                "error": "Optional cloud image generation is disabled (set AURELORA_IMAGE_API_KEY to enable). "
                "For offline designs, use /card, /chart, /pattern, or /banner.",
            }
        url = f"{self.base_url()}/images/generations"
        payload = json.dumps({"model": self.model(), "prompt": prompt.strip(), "size": "1024x1024"}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            img_url = data.get("data", [{}])[0].get("url", "")
            return {"ok": True, "url": img_url, "model": self.model()}
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, IndexError) as exc:
            return {"ok": False, "error": f"Cloud image request failed: {exc}"}
