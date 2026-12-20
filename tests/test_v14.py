"""Unit tests for AURELORA AI v1.4 features."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest

from conversation.context_handler import ContextHandler
from core.backup import BackupManager
from core.controller import AureloraController
from memory.manager import MemoryManager
from reasoning.problem_solver import ProblemSolver
from translation.dictionary import TranslationDictionary


class TestAureloraV14(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v14_")
        os.makedirs(os.path.join(self.tmp_dir, "storage", "memory"), exist_ok=True)
        os.makedirs(os.path.join(self.tmp_dir, "storage", "knowledge"), exist_ok=True)
        os.makedirs(os.path.join(self.tmp_dir, "models"), exist_ok=True)
        with open(os.path.join(self.tmp_dir, "config.json"), "w", encoding="utf-8") as fh:
            fh.write('{"version": "1.4.0"}')
        with open(os.path.join(self.tmp_dir, "storage", "memory", "long_term_memory.json"), "w", encoding="utf-8") as fh:
            fh.write('{"items": [], "preferences": {"user_name": "Nuralom"}}')

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_backup_create_list_restore(self) -> None:
        bm = BackupManager(base_dir=self.tmp_dir)
        created = bm.create_backup()
        self.assertTrue(created["ok"])
        self.assertGreaterEqual(created["files_backed_up"], 2)

        listed = bm.list_backups()
        self.assertIn(created["filename"], listed)

        # Modify file and restore from backup
        mem_path = os.path.join(self.tmp_dir, "storage", "memory", "long_term_memory.json")
        with open(mem_path, "w", encoding="utf-8") as fh:
            fh.write('{"items": [], "preferences": {}}')

        restored = bm.restore_backup(created["filename"])
        self.assertTrue(restored["ok"])
        with open(mem_path, "r", encoding="utf-8") as fh:
            content = fh.read()
        self.assertIn("Nuralom", content)

    def test_expanded_dictionary_entries(self) -> None:
        d = TranslationDictionary()
        self.assertGreaterEqual(len(d.ENTRIES), 100)
        self.assertIsNotNone(d.lookup("khulna", "en", "bn"))
        self.assertIsNotNone(d.lookup("peace", "en", "bn"))
        self.assertIsNotNone(d.lookup("algorithm", "en", "bn"))

    def test_quadratic_solver_real_and_complex(self) -> None:
        solver = ProblemSolver()
        res_real = solver.solve("solve x^2 - 5x + 6 = 0")
        self.assertTrue(res_real["ok"])
        self.assertEqual(res_real["method"], "quadratic_equation")
        self.assertIn("3", res_real["result"])
        self.assertIn("2", res_real["result"])

        res_rep = solver.solve("solve x^2 - 4x + 4 = 0")
        self.assertTrue(res_rep["ok"])
        self.assertIn("2", res_rep["result"])

        res_cmp = solver.solve("solve x^2 + 1 = 0")
        self.assertTrue(res_cmp["ok"])
        self.assertIn("i", res_cmp["result"])

    def test_context_handler_followups(self) -> None:
        mem = MemoryManager(
            memory_file=os.path.join(self.tmp_dir, "ltm.json"),
            conversation_dir=os.path.join(self.tmp_dir, "conv"),
        )
        ch = ContextHandler()
        mem.record_turn("assistant", "Water boils at 100C.", language="en", intent="knowledge")
        mem.context.update(language="en", intent="knowledge", topic="science", variables={})

        rep = ch.handle_followup("আবার বলো", mem)
        self.assertIsNotNone(rep)
        self.assertIn("Water boils at 100C.", rep or "")

        more = ch.handle_followup("আরো বলো", mem)
        self.assertIsNotNone(more)
        self.assertIn("science", more or "")

    def test_controller_profile_backup_and_followup(self) -> None:
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        ctrl_dir = os.path.join(self.tmp_dir, "ctrl_run")
        os.makedirs(ctrl_dir, exist_ok=True)
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(ctrl_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(ctrl_dir, "config.json"))

        ctrl = AureloraController(base_dir=ctrl_dir)
        r_name = ctrl.process_input("/set-name Rahim")
        self.assertIn("Rahim", r_name["response"])

        r_greet = ctrl.process_input("hello")
        self.assertIn("Rahim", r_greet["response"])

        r_prof = ctrl.process_input("/profile")
        self.assertIn("Rahim", r_prof["response"])

        r_bak = ctrl.process_input("/backup")
        self.assertIn("Offline backup created:", r_bak["response"])

        r_baks = ctrl.process_input("/backups")
        self.assertIn(".zip", r_baks["response"])
        backup_name = ctrl.backup.list_backups()[0]

        r_set2 = ctrl.process_input("/set-name OtherName")
        self.assertIn("OtherName", r_set2["response"])

        r_res = ctrl.process_input(f"/restore {backup_name}")
        self.assertIn("Restored", r_res["response"])
        self.assertEqual(ctrl.memory.long_memory.get_preference("user_name"), "Rahim")

        r_rep = ctrl.process_input("again")
        self.assertEqual(r_rep["intent"], "followup")
        self.assertIn("(Repeated)", r_rep["response"])

        r_quad = ctrl.process_input("solve x^2 - 5x + 6 = 0")
        self.assertIn("roots =", r_quad["response"])


if __name__ == "__main__":
    unittest.main()
