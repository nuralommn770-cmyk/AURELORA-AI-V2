"""Unit tests for v1.3 offline text generation models and /teach learning."""

import os
import shutil
import tempfile
import unittest

from core.controller import AureloraController
from learning.char_lm import TinyCharNeuralLM
from learning.ngram_lm import NgramLanguageModel


class TestV13TextGeneration(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="aurelora_v13_")
        base_src = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        shutil.copy(os.path.join(base_src, "config.json"), os.path.join(self.tmp, "config.json"))
        shutil.copytree(os.path.join(base_src, "datasets"), os.path.join(self.tmp, "datasets"))
        self.ctrl = AureloraController(base_dir=self.tmp)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_ngram_lm_train_save_load_generate(self) -> None:
        lm_path = os.path.join(self.tmp, "models", "experimental", "test_ngram.json")
        lm = NgramLanguageModel(model_path=lm_path)
        stats = lm.train([
            "I am AURELORA AI your calm offline assistant.",
            "আমি AURELORA AI তোমার অফলাইন সহায়ক।",
        ])
        self.assertGreater(stats["total_tokens"], 5)
        lm.save()

        loaded = NgramLanguageModel(model_path=lm_path)
        self.assertTrue(loaded.load())
        gen = loaded.generate("I am", max_new_tokens=6, temperature=0.1, seed=1)
        self.assertTrue(gen.startswith("I am"))
        self.assertIn("AURELORA", gen)

    def test_char_neural_lm_reduces_loss(self) -> None:
        model = TinyCharNeuralLM(seed=42)
        stats = model.train("aurelora builds intelligence with purpose. ", epochs=25, learning_rate=0.3)
        self.assertTrue(stats["ok"])
        self.assertLess(stats["final_loss"], stats["initial_loss"])
        sample = model.generate("a", length=12)
        self.assertEqual(len(sample), 13)

    def test_live_teach_and_generate_commands(self) -> None:
        teach_res = self.ctrl.process_input("/teach Who created Khulna University? = It was established in 1991 in Khulna, Bangladesh.")
        self.assertIn("Learned new fact", teach_res["response"])

        ask_res = self.ctrl.process_input("Who created Khulna University?")
        self.assertIn("1991", ask_res["response"])

        gen_res = self.ctrl.process_input("/generate Hello")
        self.assertIn("Offline N-gram LM", gen_res["response"])

        demo_res = self.ctrl.process_input("/char-lm-demo")
        self.assertIn("Experimental tiny character-level neural LM", demo_res["response"])


if __name__ == "__main__":
    unittest.main()
