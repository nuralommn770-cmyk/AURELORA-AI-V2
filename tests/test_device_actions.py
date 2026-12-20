"""Unit tests for safe, permission-gated phone actions and bilingual command parsing."""

import os
import shutil
import tempfile
import unittest

from core.controller import AureloraController
from device_actions.parser import DeviceActionParser
from device_actions.permissions import ActionPermissionGate


class TestDeviceActions(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = DeviceActionParser()
        self.gate = ActionPermissionGate()
        self.tmp = tempfile.mkdtemp(prefix="aurelora_act_")
        base_src = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        shutil.copy(os.path.join(base_src, "config.json"), os.path.join(self.tmp, "config.json"))
        shutil.copytree(os.path.join(base_src, "datasets"), os.path.join(self.tmp, "datasets"))
        self.ctrl = AureloraController(base_dir=self.tmp)
        self.ctrl.device_actions.dry_run = True

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_parse_bilingual_commands(self) -> None:
        call_bn = self.parser.parse("রহিমকে কল দাও")
        self.assertEqual(call_bn["action"], "call")
        self.assertEqual(call_bn["target_query"], "রহিম")
        self.assertTrue(call_bn["requires_confirmation"])

        sms_bn = self.parser.parse("রহিমকে মেসেজ পাঠাও আমি আসছি")
        self.assertEqual(sms_bn["action"], "sms")
        self.assertEqual(sms_bn["message"], "আমি আসছি")

        self.assertEqual(self.parser.parse("টর্চ অন করো")["action"], "torch")
        self.assertTrue(self.parser.parse("Flashlight on")["on"])
        self.assertFalse(self.parser.parse("টর্চ বন্ধ করো")["on"])
        self.assertEqual(self.parser.parse("Open YouTube")["app"], "youtube")
        self.assertEqual(self.parser.parse("ইউটিউব খোলো")["app"], "ইউটিউব")
        self.assertEqual(self.parser.parse("Set volume to 70")["level"], 70)

    def test_confirmation_gate_call_and_cancel(self) -> None:
        self.ctrl.process_input("/contact-add Rahim 01712345678")
        ask = self.ctrl.process_input("Call Rahim")
        self.assertTrue(ask["needs_confirmation"])
        self.assertIn("01712345678", ask["response"])

        cancelled = self.ctrl.process_input("no")
        self.assertIn("cancelled", cancelled["response"].lower())
        self.assertFalse(self.ctrl.permission_gate.has_pending())

        ask2 = self.ctrl.process_input("Call Rahim")
        self.assertTrue(ask2["needs_confirmation"])
        confirmed = self.ctrl.process_input("yes")
        self.assertIn("Dry-run OK", confirmed["response"])
        self.assertFalse(self.ctrl.permission_gate.has_pending())

    def test_sms_requires_confirmation_in_bangla(self) -> None:
        self.ctrl.process_input("/contact-add রহিম 01711112222")
        ask = self.ctrl.process_input("রহিমকে মেসেজ পাঠাও আমি আসছি")
        self.assertTrue(ask["needs_confirmation"])
        self.assertIn("আমি আসছি", ask["response"])

        confirmed = self.ctrl.process_input("হ্যাঁ")
        self.assertIn("Dry-run OK", confirmed["response"])

    def test_torch_and_app_open_dry_run(self) -> None:
        t = self.ctrl.process_input("Flashlight on")
        self.assertIn("Dry-run OK", t["response"])
        a = self.ctrl.process_input("Open YouTube")
        self.assertIn("Dry-run OK", a["response"])

    def test_voice_toggle_command(self) -> None:
        on_res = self.ctrl.process_input("/voice on")
        self.assertIn("ON", on_res["response"])
        off_res = self.ctrl.process_input("/voice off")
        self.assertIn("OFF", off_res["response"])


if __name__ == "__main__":
    unittest.main()
