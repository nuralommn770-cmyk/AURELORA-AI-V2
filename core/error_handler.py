"""Centralized logging and error handling for AURELORA AI."""

from __future__ import annotations

import logging
import os
import traceback
from logging.handlers import RotatingFileHandler
from typing import Any, Callable, Dict


class ErrorHandler:
    """Handles exceptions gracefully and writes structured logs."""

    def __init__(self, log_file: str = "logs/aurelora.log", max_bytes: int = 2_097_152) -> None:
        self.log_file = log_file
        self.error_history: list[Dict[str, Any]] = []
        os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)

        self.logger = logging.getLogger("AURELORA_AI")
        self.logger.setLevel(logging.INFO)
        for existing in list(self.logger.handlers):
            existing.close()
        self.logger.handlers.clear()

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler = RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=3, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

    def log_info(self, message: str) -> None:
        self.logger.info(message)

    def log_warning(self, message: str) -> None:
        self.logger.warning(message)

    def record_error(self, module_name: str, exc: Exception, context: str = "") -> Dict[str, Any]:
        entry = {
            "module": module_name,
            "error_type": type(exc).__name__,
            "message": str(exc),
            "context": context,
            "traceback": traceback.format_exc(),
        }
        self.error_history.append(entry)
        if len(self.error_history) > 100:
            self.error_history = self.error_history[-100:]
        self.logger.error("[%s] %s: %s | ctx=%s", module_name, entry["error_type"], entry["message"], context)
        return entry

    def safe_call(
        self,
        module_name: str,
        func: Callable[..., Any],
        *args: Any,
        default: Any = None,
        context: str = "",
        **kwargs: Any,
    ) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            self.record_error(module_name, exc, context=context)
            return default

    def get_recent_errors(self, limit: int = 10) -> list[Dict[str, Any]]:
        return self.error_history[-limit:]

    def clear_errors(self) -> None:
        self.error_history.clear()
