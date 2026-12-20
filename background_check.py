"""Standalone background reminder checker for Termux:API (`termux-job-scheduler`)."""

from __future__ import annotations

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from productivity.clock_tools import ClockTools
from productivity.smart_scheduler import SmartScheduler


def run_check(base_dir: str = BASE_DIR, dry_run: bool = False) -> int:
    sched_path = os.path.join(base_dir, "storage", "memory", "scheduled_reminders.json")
    scheduler = SmartScheduler(filepath=sched_path)
    clock = ClockTools(dry_run=dry_run)
    due = scheduler.pop_due()
    for item in due:
        clock.notify("AURELORA AI Reminder", str(item.get("task", "Reminder")))
    return len(due)


if __name__ == "__main__":
    fired = run_check()
    if fired:
        print(f"AURELORA background check: triggered {fired} due reminder(s).")
