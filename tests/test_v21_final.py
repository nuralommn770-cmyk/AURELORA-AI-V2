"""Unit tests for AURELORA AI v2.1 (diagnostics, wake listener, optional cloud image hook)."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest

from core.cloud_connector import OptionalCloudImage
from core.controller import AureloraController
from core.diagnostics import run_diagnostics
from voice.wake_listener import run_wake_listener


class TestV21Final(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v21_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_self_test_diagnostics_command(self) -> None:
        rep = run_diagnostics(self.ctrl)
        self.assertTrue(str(rep["version"]).startswith("2."))
        self.assertGreaterEqual(int(rep["knowledge_facts"]), 55)
        self.assertGreaterEqual(int(rep["dictionary_entries"]), 150)

        r = self.ctrl.process_input("সেলফ টেস্ট করো")
        self.assertIn("Self-Test Report", r["response"])
        self.assertIn("Termux:API tools ready:", r["response"])

    def test_cloud_image_disabled_without_key(self) -> None:
        img = OptionalCloudImage()
        self.assertFalse(img.is_configured())
        r = self.ctrl.process_input("/cloud-image sunset over khulna")
        self.assertIn("disabled", r["response"])

    def test_wake_listener_reports_requirement_gracefully(self) -> None:
        msg = run_wake_listener(self.ctrl, max_cycles=1)
        self.assertIn("Termux:API", msg)

    def test_android_app_syntax_valid(self) -> None:
        app_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "android_app.py"))
        with open(app_path, "r", encoding="utf-8") as fh:
            compile(fh.read(), app_path, "exec")


if __name__ == "__main__":
    unittest.main()
