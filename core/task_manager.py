"""Task tracker and lightweight performance monitor for AURELORA AI."""

from __future__ import annotations

import os
import resource
import time
from typing import Any, Dict, List


class TaskManager:
    """Tracks executed tasks, latencies, and process RAM consumption."""

    def __init__(self) -> None:
        self._tasks: List[Dict[str, Any]] = []
        self._start_time = time.perf_counter()

    def record_task(self, name: str, duration_ms: float, status: str = "ok") -> None:
        self._tasks.append(
            {
                "name": name,
                "duration_ms": round(duration_ms, 3),
                "status": status,
                "timestamp": time.time(),
            }
        )
        if len(self._tasks) > 200:
            self._tasks = self._tasks[-200:]

    def uptime_seconds(self) -> float:
        return round(time.perf_counter() - self._start_time, 2)

    def memory_usage_mb(self) -> float:
        # On Linux/Android Termux, ru_maxrss is in kilobytes.
        try:
            rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            return round(rss_kb / 1024.0, 2)
        except Exception:  # noqa: BLE001
            return 0.0

    def system_snapshot(self) -> Dict[str, Any]:
        avg_ms = 0.0
        if self._tasks:
            avg_ms = round(sum(t["duration_ms"] for t in self._tasks) / len(self._tasks), 3)
        return {
            "uptime_seconds": self.uptime_seconds(),
            "tasks_executed": len(self._tasks),
            "avg_latency_ms": avg_ms,
            "peak_ram_mb": self.memory_usage_mb(),
            "pid": os.getpid(),
        }
