"""Unit tests for short-term and long-term memory."""

import os
import tempfile
import unittest

from memory.long_memory import LongTermMemory
from memory.short_memory import ShortTermMemory


class TestMemoryEngine(unittest.TestCase):
    def test_short_term_memory_limit(self) -> None:
        stm = ShortTermMemory(max_turns=3)
        for i in range(5):
            stm.add_turn("user", f"msg {i}")
        self.assertEqual(stm.count(), 3)
        self.assertEqual(stm.last_user_message(), "msg 4")

    def test_long_term_crud_and_secret_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ltm.json")
            ltm = LongTermMemory(filepath=path)
            self.assertFalse(ltm.save_fact("my password is secret")["saved"])
            self.assertFalse(ltm.save_fact("OTP 123456")["saved"])

            saved = ltm.save_fact("User studies Python", key="study")
            self.assertTrue(saved["saved"])
            item_id = saved["item"]["id"]

            # Reload from disk to confirm persistence
            ltm2 = LongTermMemory(filepath=path)
            self.assertEqual(len(ltm2.list_facts()), 1)
            self.assertTrue(ltm2.update_fact(item_id, "User studies Python and AI"))
            self.assertIn("AI", ltm2.search("AI")[0]["content"])
            self.assertTrue(ltm2.delete_fact(item_id))
            self.assertEqual(len(ltm2.list_facts()), 0)


if __name__ == "__main__":
    unittest.main()
