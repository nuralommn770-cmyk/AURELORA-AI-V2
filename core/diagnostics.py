"""On-device self-test and diagnostics report for AURELORA AI (Termux & Android)."""

from __future__ import annotations

import platform
import shutil
import sys
from typing import Any, Dict


def run_diagnostics(controller: Any) -> Dict[str, object]:
    """Checks core offline modules, data counts, network status, optional cloud keys, and Termux:API."""
    termux_cmds = {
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
        "notification": "termux-notification",
        "job_scheduler": "termux-job-scheduler",
    }
    termux_status = {name: (shutil.which(cmd) is not None) for name, cmd in termux_cmds.items()}
    ready_count = sum(1 for ok in termux_status.values() if ok)

    return {
        "version": controller.settings.get("version"),
        "python": sys.version.split()[0],
        "platform": platform.machine(),
        "knowledge_facts": controller.knowledge_db.count_facts(),
        "dictionary_entries": len(controller.translator.dictionary.ENTRIES),
        "ngram_tokens": controller.ngram_lm.total_tokens,
        "contacts": len(controller.contacts.list_aliases()),
        "reminders": len(controller.reminders.list_items()),
        "scheduled_reminders": len(controller.scheduler.list_pending()),
        "backups": len(controller.backup.list_backups()),
        "assistant_mode": controller.assistant_mode,
        "voice_profile": controller.voice_out.profile_name,
        "network_mode": controller.network.mode,
        "network_active": controller.network.active_state(),
        "cloud_llm_key_set": controller.cloud_llm.is_configured(),
        "cloud_image_key_set": controller.cloud_image.is_configured(),
        "termux_ready": ready_count,
        "termux_total": len(termux_cmds),
        "termux_tools": termux_status,
    }


def format_diagnostics(report: Dict[str, object]) -> str:
    tools = report.get("termux_tools", {})
    missing = [k for k, v in tools.items() if not v] if isinstance(tools, dict) else []
    lines = [
        f"AURELORA AI v{report['version']} Self-Test Report",
        f"  Python: {report['python']} ({report['platform']})",
        f"  Knowledge facts: {report['knowledge_facts']} | Dictionary: {report['dictionary_entries']} | LM tokens: {report['ngram_tokens']}",
        f"  Contacts: {report['contacts']} | Reminders: {report['reminders']} | Scheduled: {report['scheduled_reminders']} | Backups: {report['backups']}",
        f"  Assistant mode: {'ON' if report['assistant_mode'] else 'OFF'} | Voice profile: {report['voice_profile']}",
        f"  Network: {report['network_active']} (mode: {report['network_mode']})",
        f"  Cloud LLM key: {'SET' if report['cloud_llm_key_set'] else 'NOT SET'} | Cloud Image key: {'SET' if report['cloud_image_key_set'] else 'NOT SET'}",
        f"  Termux:API tools ready: {report['termux_ready']}/{report['termux_total']}",
    ]
    if missing:
        lines.append(f"  Missing Termux tools: {', '.join(missing)}")
        lines.append("  Tip: Install Termux:API app + run: pkg install termux-api")
    return "\n".join(lines)
