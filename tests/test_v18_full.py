"""Unit tests for AURELORA AI v1.8 (Banglish, Clock/Timer, Weather, DocReader, Voice Profiles, Wake Word, Optional Cloud)."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

from core.cloud_connector import OptionalCloudLLM
from core.controller import AureloraController
from knowledge.doc_reader import LocalDocumentReader
from language.banglish import BanglishNormalizer
from voice.speech_output import SpeechOutput


class TestV18AllUpgrades(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="aurelora_v18_")
        src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        shutil.copytree(os.path.join(src_dir, "datasets"), os.path.join(self.tmp_dir, "datasets"))
        shutil.copy(os.path.join(src_dir, "config.json"), os.path.join(self.tmp_dir, "config.json"))
        self.ctrl = AureloraController(base_dir=self.tmp_dir)
        self.ctrl.device_actions.dry_run = True
        self.ctrl.clock.dry_run = True

    def tearDown(self) -> None:
        self.ctrl.clock.cancel_all()
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_banglish_normalization(self) -> None:
        bn = BanglishNormalizer()
        self.assertEqual(bn.normalize("somoy koto"), "সময় কত")
        self.assertEqual(bn.normalize("battery koto"), "battery status")
        self.assertEqual(bn.normalize("amar nam Rahim"), "/set-name Rahim")
        self.assertEqual(bn.normalize("khulnar abohawa kemon"), "/weather khulna")
        self.assertEqual(bn.normalize("timer 10 sec"), "/timer 10s")

    def test_wake_word_and_voice_profiles(self) -> None:
        woke, rest = SpeechOutput.strip_wake_word("হেই অরেলোরা সময় কত")
        self.assertTrue(woke)
        self.assertEqual(rest, "সময় কত")

        so = SpeechOutput()
        self.assertEqual(len(so.list_profiles()), 4)
        self.assertTrue(so.set_profile("calm"))
        self.assertEqual(so.rate, 0.85)
        self.assertFalse(so.set_profile("unknown_profile"))

    def test_local_doc_reader_and_summarizer(self) -> None:
        note = os.path.join(self.tmp_dir, "note.txt")
        with open(note, "w", encoding="utf-8") as fh:
            fh.write(
                "AURELORA AI runs offline on Android phones with Termux. "
                "It supports Bangla, English, and Chinese commands without needing a GPU. "
                "Users can back up memory and knowledge files into a single zip archive."
            )
        dr = LocalDocumentReader()
        res = dr.summarize(note, max_sentences=2)
        self.assertTrue(res["ok"])
        self.assertTrue(len(str(res["summary"])) > 20)

        r_ctrl = self.ctrl.process_input(f"/summarize {note}")
        self.assertIn("Summary", r_ctrl["response"])

    def test_time_date_timer_weather_and_cloud_disabled(self) -> None:
        self.assertIn("সময়", self.ctrl.process_input("হেই অরেলোরা somoy koto")["response"])
        self.assertIn("তারিখ", self.ctrl.process_input("ajker tarikh")["response"])
        self.assertIn("Timer started", self.ctrl.process_input("timer 5 sec")["response"])

        fake_weather = {
            "ok": True,
            "city": "Khulna, Bangladesh",
            "temperature_c": 27.5,
            "humidity_pct": 62,
            "wind_kmh": 10.2,
            "source": "Open-Meteo",
        }
        with patch.object(self.ctrl.network, "should_use_online", return_value=True), \
             patch.object(self.ctrl.network, "fetch_weather", return_value=fake_weather):
            rw = self.ctrl.process_input("আবহাওয়া কেমন")
            self.assertIn("Khulna, Bangladesh", rw["response"])
            self.assertIn("27.5°C", rw["response"])

        r_cloud = self.ctrl.process_input("/cloud hi")
        self.assertIn("disabled", r_cloud["response"])
        self.assertFalse(OptionalCloudLLM().is_configured())

        r_vp = self.ctrl.process_input("ভয়েস প্রোফাইল calm")
        self.assertIn("calm", r_vp["response"])


if __name__ == "__main__":
    unittest.main()
