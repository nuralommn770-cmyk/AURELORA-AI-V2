"""Unit tests for AURELORA AI v1.7 Assistant Connect Mode & extra Termux:API phone controls."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest

from core.controller import AureloraController
from device_actions.parser import DeviceActionParser
from language.natural_commands import NaturalCommandParser


class TestV17AssistantConnect(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v17_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)
        self.ctrl.device_actions.dry_run = True

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_parser_v17_actions(self) -> None:
        dp = DeviceActionParser()
        self.assertEqual(dp.parse("ব্যাটারি কত")["action"], "battery")
        self.assertEqual(dp.parse("battery status")["action"], "battery")
        self.assertEqual(dp.parse("ভাইব্রেট করো")["action"], "vibrate")
        self.assertEqual(dp.parse("ব্রাইটনেস 80 করো")["level"], 80)
        self.assertEqual(dp.parse("brightness 45")["level"], 45)
        self.assertEqual(dp.parse("ক্লিপবোর্ড পড়ো")["action"], "clipboard_get")
        c = dp.parse("কপি করো হ্যালো খুলনা")
        self.assertEqual(c["action"], "clipboard_set")
        self.assertEqual(c["text"], "হ্যালো খুলনা")

    def test_natural_commands_assistant_toggle(self) -> None:
        nc = NaturalCommandParser()
        self.assertEqual(nc.parse("অ্যাসিস্ট্যান্ট মোড চালু করো"), "/assistant on")
        self.assertEqual(nc.parse("অ্যাসিস্ট্যান্ট মোড বন্ধ করো"), "/assistant off")
        self.assertEqual(nc.parse("assistant status"), "/assistant status")

    def test_controller_assistant_mode_and_dry_run_actions(self) -> None:
        r_on = self.ctrl.process_input("অ্যাসিস্ট্যান্ট মোড চালু করো")
        self.assertTrue(self.ctrl.assistant_mode)
        self.assertTrue(self.ctrl.voice_out.enabled)
        self.assertIn("অ্যাসিস্ট্যান্ট মোড চালু", r_on["response"])

        for phrase in ("ব্যাটারি কত", "ভাইব্রেট করো", "ব্রাইটনেস 70 করো", "ক্লিপবোর্ড পড়ো", "কপি করো test"):
            res = self.ctrl.process_input(phrase)
            self.assertIn("[Dry-run OK]", res["response"])

        r_off = self.ctrl.process_input("অ্যাসিস্ট্যান্ট মোড বন্ধ করো")
        self.assertFalse(self.ctrl.assistant_mode)
        self.assertFalse(self.ctrl.voice_out.enabled)
        self.assertIn("বন্ধ", r_off["response"])


if __name__ == "__main__":
    unittest.main()
