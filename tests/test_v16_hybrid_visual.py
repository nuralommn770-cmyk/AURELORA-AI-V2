"""Unit tests for AURELORA AI v1.6 offline visual generators & auto hybrid online/offline mode."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

from core.controller import AureloraController
from core.network import NetworkManager
from creative.visual_generator import OfflineVisualGenerator
from language.natural_commands import NaturalCommandParser


class TestV16HybridAndVisual(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v16_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_offline_visual_generators_create_valid_svg(self) -> None:
        vg = OfflineVisualGenerator(output_dir=os.path.join(self.tmp_dir, "gen"))
        card = vg.generate_svg_card("Salam", "From Khulna", theme="forest")
        self.assertTrue(card["ok"])
        self.assertTrue(os.path.isfile(str(card["path"])))
        with open(str(card["path"]), "r", encoding="utf-8") as fh:
            self.assertIn("<svg", fh.read())

        title, items = vg.parse_chart_spec("Sales | Jan:10, Feb:25, Mar:18")
        chart = vg.generate_svg_bar_chart(title, items)
        self.assertTrue(chart["ok"])
        self.assertEqual(chart["bars"], 3)

        pat = vg.generate_svg_pattern("mandala")
        self.assertTrue(pat["ok"])
        self.assertEqual(pat["style"], "mandala")

        banner = vg.generate_ascii_banner("AURELORA")
        self.assertIn("AURELORA", banner)

    def test_network_manager_modes_and_fallback(self) -> None:
        nm = NetworkManager(mode="auto", timeout=1.0, allow_online_lookup=True)
        with patch.object(nm, "is_online", return_value=False):
            self.assertEqual(nm.active_state(), "offline")
            self.assertFalse(nm.should_use_online())

        with patch.object(nm, "is_online", return_value=True):
            self.assertEqual(nm.active_state(), "online")
            self.assertTrue(nm.should_use_online())
            nm.set_mode("offline")
            self.assertFalse(nm.should_use_online())
            self.assertEqual(nm.active_state(), "offline")

    def test_controller_hybrid_online_fallback_mocked(self) -> None:
        fake_wiki = {
            "ok": True,
            "title": "Bangladesh",
            "summary": "Bangladesh is a country in South Asia.",
            "url": "https://en.wikipedia.org/wiki/Bangladesh",
            "source": "Wikipedia (en)",
        }
        with patch.object(self.ctrl.network, "should_use_online", return_value=True), \
             patch.object(self.ctrl.network, "fetch_wikipedia_summary", return_value=fake_wiki):
            res = self.ctrl.process_input("what is xyzzyquantum99999")
            self.assertIn("[Online: Wikipedia (en)]", res["response"])
            self.assertIn("South Asia", res["response"])

    def test_slash_free_v16_natural_commands(self) -> None:
        p = NaturalCommandParser()
        self.assertEqual(p.parse("নেট চেক করো"), "/net")
        self.assertEqual(p.parse("অফলাইন মোড"), "/offline")
        self.assertEqual(p.parse("অনলাইন মোড"), "/online")
        self.assertEqual(p.parse("অটো মোড"), "/auto")
        self.assertEqual(p.parse("কার্ড বানাও ঈদ মোবারক | শুভেচ্ছা"), "/card ঈদ মোবারক | শুভেচ্ছা")
        self.assertEqual(p.parse("চার্ট বানাও A:10, B:20"), "/chart A:10, B:20")
        self.assertEqual(p.parse("প্যাটার্ন বানাও spiral"), "/pattern spiral")
        self.assertEqual(p.parse("ব্যানার বানাও AURELORA"), "/banner AURELORA")

        r_card = self.ctrl.process_input("কার্ড বানাও হ্যালো | খুলনা")
        self.assertIn("Offline SVG card saved:", r_card["response"])

        r_chart = self.ctrl.process_input("চার্ট বানাও Jan:10, Feb:30")
        self.assertIn("Offline SVG bar chart saved", r_chart["response"])

        r_off = self.ctrl.process_input("অফলাইন মোড")
        self.assertIn("OFFLINE", r_off["response"])

        r_auto = self.ctrl.process_input("অটো মোড")
        self.assertIn("AUTO hybrid", r_auto["response"])


if __name__ == "__main__":
    unittest.main()
