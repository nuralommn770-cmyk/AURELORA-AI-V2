"""Integration tests for AureloraController."""

import os
import shutil
import tempfile
import unittest

from core.controller import AureloraController


class TestCoreController(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="aurelora_test_")
        base_src = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        shutil.copy(os.path.join(base_src, "config.json"), os.path.join(self.tmp, "config.json"))
        shutil.copytree(os.path.join(base_src, "datasets"), os.path.join(self.tmp, "datasets"))
        self.ctrl = AureloraController(base_dir=self.tmp)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_greeting_and_identity(self) -> None:
        res_en = self.ctrl.process_input("Hello")
        self.assertEqual(res_en["intent"], "greeting")
        self.assertIn("AURELORA AI", res_en["response"])

        res_bn = self.ctrl.process_input("তুমি কে?")
        self.assertEqual(res_bn["language"], "bn")
        self.assertEqual(res_bn["intent"], "identity")

    def test_blueprint_reasoning_example(self) -> None:
        res = self.ctrl.process_input("If A = 10 and B = 20, calculate A + B")
        self.assertEqual(res["epistemic_status"], "known")
        self.assertIn("30", res["response"])

    def test_knowledge_lookup_and_honest_unknown(self) -> None:
        res_known = self.ctrl.process_input("What is Python?")
        self.assertIn("programming language", res_known["response"].lower())

        res_unknown = self.ctrl.process_input("Zorbaxian quantum potato density?")
        self.assertEqual(res_unknown["epistemic_status"], "unknown")

    def test_memory_command_blocks_secrets(self) -> None:
        blocked = self.ctrl.process_input("/remember my password is 12345")
        self.assertIn("blocked", blocked["response"].lower())

        saved = self.ctrl.process_input("/remember I love building AI in Termux")
        self.assertIn("Saved memory #1", saved["response"])

        listed = self.ctrl.process_input("/memory")
        self.assertIn("Termux", listed["response"])

        deleted = self.ctrl.process_input("/forget 1")
        self.assertIn("Deleted memory #1", deleted["response"])

    def test_status_command(self) -> None:
        res = self.ctrl.process_input("/status")
        self.assertIn("OFFLINE", res["response"])
        self.assertIn("Peak RAM", res["response"])


if __name__ == "__main__":
    unittest.main()
