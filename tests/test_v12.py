"""Unit tests for v1.2 upgrades: persistent contacts, reminders, fuzzy matching, Android bridge."""

import os
import shutil
import tempfile
import unittest

from core.controller import AureloraController
from device_actions.contacts import ContactResolver
from productivity.reminders import ReminderManager
from voice.android_bridge import AndroidNativeBridge


class TestV12Upgrades(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="aurelora_v12_")
        base_src = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        shutil.copy(os.path.join(base_src, "config.json"), os.path.join(self.tmp, "config.json"))
        shutil.copytree(os.path.join(base_src, "datasets"), os.path.join(self.tmp, "datasets"))
        self.ctrl = AureloraController(base_dir=self.tmp)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_persistent_contacts_survive_reload(self) -> None:
        c_file = os.path.join(self.tmp, "storage", "memory", "contacts.json")
        self.ctrl.process_input("/contact-add Ammu 01700001111")
        reloaded = ContactResolver(contacts_file=c_file)
        self.assertEqual(reloaded.find("Ammu")[0]["number"], "01700001111")
        self.assertTrue(reloaded.delete_alias("Ammu"))
        self.assertEqual(len(reloaded.list_aliases()), 0)

    def test_reminders_lifecycle(self) -> None:
        add_res = self.ctrl.process_input("/remind Study Python tonight")
        self.assertIn("Reminder #1 saved", add_res["response"])
        list_res = self.ctrl.process_input("/reminders")
        self.assertIn("Study Python tonight", list_res["response"])
        done_res = self.ctrl.process_input("/done 1")
        self.assertIn("done", done_res["response"].lower())
        r_file = os.path.join(self.tmp, "storage", "memory", "reminders.json")
        self.assertEqual(len(ReminderManager(filepath=r_file).list_items()), 0)

    def test_fuzzy_matching_handles_typo(self) -> None:
        res = self.ctrl.process_input("What is the captial of Banglades?")
        self.assertIn("Dhaka", res["response"])

    def test_expanded_knowledge_seed_count(self) -> None:
        self.assertGreaterEqual(self.ctrl.knowledge_db.count_facts(), 30)

    def test_android_bridge_fails_gracefully_outside_apk(self) -> None:
        bridge = AndroidNativeBridge()
        self.assertFalse(bridge.is_available())
        self.assertFalse(bridge.dial_number("01700000000")["ok"])


if __name__ == "__main__":
    unittest.main()
