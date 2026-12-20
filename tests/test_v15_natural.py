"""Unit tests for AURELORA AI v1.5 slash-free natural commands (Bangla/English/Chinese)."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest

from core.controller import AureloraController
from language.natural_commands import NaturalCommandParser


class TestV15NaturalCommands(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = NaturalCommandParser()
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v15_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_parser_bangla_and_english_mappings(self) -> None:
        self.assertEqual(self.parser.parse("ভয়েস অন করো"), "/voice on")
        self.assertEqual(self.parser.parse("voice off"), "/voice off")
        self.assertEqual(self.parser.parse("ব্যাকআপ নাও"), "/backup")
        self.assertEqual(self.parser.parse("ব্যাকআপ দেখাও"), "/backups")
        self.assertEqual(self.parser.parse("আমার নাম নূরআলম"), "/set-name নূরআলম")
        self.assertEqual(self.parser.parse("my name is Rahim"), "/set-name Rahim")
        self.assertEqual(self.parser.parse("প্রোফাইল দেখাও"), "/profile")
        self.assertEqual(self.parser.parse("রিমাইন্ডার দাও পানি খাবো"), "/remind পানি খাবো")
        self.assertEqual(self.parser.parse("remind me to read book"), "/remind read book")
        self.assertEqual(self.parser.parse("রিমাইন্ডার দেখাও"), "/reminders")
        self.assertEqual(self.parser.parse("রিমাইন্ডার 2 শেষ"), "/done 2")
        self.assertEqual(self.parser.parse("কন্টাক্ট সেভ করো করিম 01712345678"), "/contact-add করিম 01712345678")
        self.assertEqual(self.parser.parse("কন্টাক্ট দেখাও"), "/contacts")
        self.assertEqual(self.parser.parse("স্ট্যাটাস দেখাও"), "/status")
        self.assertEqual(self.parser.parse("কী কী করতে পারো"), "/help")
        self.assertEqual(self.parser.parse("শিখে নাও আমার শহর = খুলনা"), "/teach আমার শহর = খুলনা")
        self.assertEqual(self.parser.parse("generate AI"), "/generate AI")

    def test_controller_executes_slash_free_bangla_features(self) -> None:
        r_name = self.ctrl.process_input("আমার নাম করিম")
        self.assertIn("করিম", r_name["response"])

        r_greet = self.ctrl.process_input("হ্যালো")
        self.assertIn("করিম", r_greet["response"])

        r_prof = self.ctrl.process_input("প্রোফাইল দেখাও")
        self.assertIn("করিম", r_prof["response"])

        r_rem = self.ctrl.process_input("রিমাইন্ডার দাও ওষুধ খাওয়া")
        self.assertIn("Reminder #", r_rem["response"])

        r_rems = self.ctrl.process_input("রিমাইন্ডার দেখাও")
        self.assertIn("ওষুধ খাওয়া", r_rems["response"])

        r_bak = self.ctrl.process_input("ব্যাকআপ নাও")
        self.assertIn("Offline backup created:", r_bak["response"])

        r_teach = self.ctrl.process_input("শিখে নাও প্রিয় রং = নীল")
        self.assertIn("Learned new fact #", r_teach["response"])

        r_voice = self.ctrl.process_input("ভয়েস অন করো")
        self.assertIn("Voice output turned ON", r_voice["response"])

        r_status = self.ctrl.process_input("স্ট্যাটাস দেখাও")
        self.assertIn("AURELORA AI", r_status["response"])


if __name__ == "__main__":
    unittest.main()
