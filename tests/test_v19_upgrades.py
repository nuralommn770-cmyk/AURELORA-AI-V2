"""Unit tests for AURELORA AI v1.9 (smart scheduler, encrypted backup, log cleanup, expanded KB & dictionary)."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta

from core.backup import BackupManager
from core.controller import AureloraController
from productivity.smart_scheduler import SmartScheduler
from translation.dictionary import TranslationDictionary


class TestV19Upgrades(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v19_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)
        self.ctrl.clock.dry_run = True

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_smart_scheduler_bangla_and_english(self) -> None:
        ss = SmartScheduler(filepath=os.path.join(self.tmp_dir, "sched.json"))
        now = datetime(2026, 12, 20, 10, 0, 0)

        r1 = ss.schedule("in 15 minutes drink water", now=now)
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["item"]["due_at"], "2026-12-20T10:15:00")

        r2 = ss.schedule("কাল সকাল 8 টায় ওষুধ", now=now)
        self.assertTrue(r2["ok"])
        self.assertTrue(str(r2["item"]["due_at"]).startswith("2026-12-21T08:00"))

        due = ss.pop_due(now=now + timedelta(minutes=20))
        self.assertEqual(len(due), 1)
        self.assertIn("drink water", str(due[0]["task"]))

    def test_encrypted_backup_and_cleanup(self) -> None:
        self.ctrl.process_input("/set-name Nuralom")
        res = self.ctrl.backup.create_encrypted_backup("mySecret123")
        self.assertTrue(res["ok"])
        fname = str(res["filename"])
        self.assertTrue(fname.endswith(".abak"))

        # Wrong passphrase must fail integrity check
        bad = self.ctrl.backup.restore_encrypted_backup(fname, "wrongPass")
        self.assertFalse(bad["ok"])

        # Right passphrase restores
        self.ctrl.memory.long_memory.set_preference("user_name", "Temp")
        good = self.ctrl.backup.restore_encrypted_backup(fname, "mySecret123")
        self.assertTrue(good["ok"])
        self.ctrl.memory.long_memory.load()
        self.assertEqual(self.ctrl.memory.long_memory.get_preference("user_name"), "Nuralom")

        # Cleanup old conversation logs
        cdir = os.path.join(self.tmp_dir, "storage", "conversations")
        os.makedirs(cdir, exist_ok=True)
        for i in range(5):
            with open(os.path.join(cdir, f"session_{i}.json"), "w", encoding="utf-8") as fh:
                fh.write("[]")
        removed = self.ctrl.backup.cleanup_old_sessions(keep_last=2)
        self.assertEqual(removed, 3)

    def test_expanded_knowledge_and_dictionary_counts(self) -> None:
        self.assertGreaterEqual(self.ctrl.knowledge_db.count_facts(), 55)
        self.assertGreaterEqual(len(TranslationDictionary.ENTRIES), 150)

    def test_controller_schedule_and_lock_commands(self) -> None:
        r = self.ctrl.process_input("/schedule 10 মিনিট পর পানি খাবো")
        self.assertIn("Scheduled #", r["response"])
        rl = self.ctrl.process_input("শিডিউল দেখাও")
        self.assertIn("পানি খাবো", rl["response"])
        rb = self.ctrl.process_input("/backup-lock testkey")
        self.assertIn(".abak", rb["response"])


if __name__ == "__main__":
    unittest.main()
