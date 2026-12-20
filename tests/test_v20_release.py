"""Unit tests for AURELORA AI v2.0 (background checker + seamless offline/Cloud LLM/Wikipedia hybrid routing)."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from background_check import run_check
from core.controller import AureloraController
from productivity.smart_scheduler import SmartScheduler


class TestV20Release(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v20_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)
        self.ctrl.clock.dry_run = True

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_background_check_triggers_due_reminders(self) -> None:
        sched_path = os.path.join(self.tmp_dir, "storage", "memory", "scheduled_reminders.json")
        ss = SmartScheduler(filepath=sched_path)
        past_due = datetime.now() - timedelta(minutes=2)
        ss._items.append({"id": 1, "task": "Take medicine", "due_at": past_due.isoformat(timespec="seconds"), "triggered": False})
        ss.save()

        fired = run_check(base_dir=self.tmp_dir, dry_run=True)
        self.assertEqual(fired, 1)
        self.assertEqual(run_check(base_dir=self.tmp_dir, dry_run=True), 0)

    def test_online_prefers_cloud_llm_when_configured(self) -> None:
        fake_llm = {"ok": True, "response": "Cloud AI deep reply!", "model": "mock-llm"}
        with patch.object(self.ctrl.network, "should_use_online", return_value=True), \
             patch.object(self.ctrl.cloud_llm, "is_configured", return_value=True), \
             patch.object(self.ctrl.cloud_llm, "chat", return_value=fake_llm):
            res = self.ctrl.process_input("what is xyzzycloud99999")
            self.assertIn("[Cloud AI: mock-llm]", res["response"])
            self.assertIn("Cloud AI deep reply!", res["response"])

    def test_release_files_and_version(self) -> None:
        self.assertTrue(str(self.ctrl.settings.get("version")).startswith("2."))
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.assertTrue(os.path.isfile(os.path.join(root, "background_check.py")))
        self.assertTrue(os.path.isfile(os.path.join(root, "setup_background_jobs.sh")))
        self.assertTrue(os.path.isfile(os.path.join(root, "README_BN.md")))


if __name__ == "__main__":
    unittest.main()
