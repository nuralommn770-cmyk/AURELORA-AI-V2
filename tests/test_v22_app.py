"""Unit tests for AURELORA AI v2.2 Android app design, Inform screen command guide & APK config."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest

from core.command_guide import count_commands, format_command_guide, search_commands
from core.controller import AureloraController


class TestV22AndroidApp(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v22_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_command_guide_and_inform_command(self) -> None:
        self.assertGreaterEqual(count_commands(), 40)
        hits = search_commands("backup")
        self.assertTrue(len(hits) >= 1)
        guide_text = format_command_guide("weather")
        self.assertIn("/weather", guide_text)

        r = self.ctrl.process_input("ইনফর্ম")
        self.assertIn("Inform (Command Guide)", r["response"])
        self.assertIn("/schedule", r["response"])

    def test_android_app_v22_compiles_cleanly(self) -> None:
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        app_path = os.path.join(root, "android_app.py")
        with open(app_path, "r", encoding="utf-8") as fh:
            src = fh.read()
        compile(src, app_path, "exec")
        self.assertIn("InformScreen", src)
        self.assertIn("ToolsScreen", src)
        self.assertIn("MemoryScreen", src)
        self.assertIn("ChatScreen", src)

    def test_buildozer_spec_v22_permissions(self) -> None:
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        with open(os.path.join(root, "buildozer.spec"), "r", encoding="utf-8") as fh:
            spec = fh.read()
        self.assertIn("version = 2.2.0", spec)
        self.assertIn("INTERNET", spec)
        self.assertIn("VIBRATE", spec)


if __name__ == "__main__":
    unittest.main()
