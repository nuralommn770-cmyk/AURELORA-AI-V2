"""Unit tests for learning, tiny neural network, translation, and coding safety."""

import os
import tempfile
import unittest

from coding.python_helper import PythonHelper
from learning.evaluator import ModelEvaluator
from learning.neural_net import run_xor_experiment
from learning.trainer import IntentTrainer
from learning.validator import DatasetValidator
from translation.translator import Translator


class TestLearningAndTools(unittest.TestCase):
    def test_dataset_validator(self) -> None:
        val = DatasetValidator()
        valid, rejected = val.filter_valid(
            [
                {"input": "Hi", "intent": "greeting", "language": "en"},
                {"input": "", "intent": "greeting", "language": "en"},
                {"input": "Hola", "intent": "greeting", "language": "es"},
            ]
        )
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(rejected), 2)

    def test_intent_trainer_and_evaluator(self) -> None:
        samples = [
            {"input": "hello friend", "intent": "greeting", "language": "en"},
            {"input": "hi there", "intent": "greeting", "language": "en"},
            {"input": "calculate 5 + 5", "intent": "math", "language": "en"},
            {"input": "solve equation", "intent": "math", "language": "en"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            model_path = os.path.join(tmp, "model.json")
            trainer = IntentTrainer(model_path=model_path)
            trainer.train(samples)
            trainer.save()

            loaded = IntentTrainer(model_path=model_path)
            self.assertTrue(loaded.load())
            ev = ModelEvaluator().evaluate(samples, loaded.predict)
            self.assertGreaterEqual(ev["accuracy"], 0.75)

    def test_xor_neural_network_converges(self) -> None:
        res = run_xor_experiment()
        preds = res["predictions"]
        self.assertLess(preds["[0.0, 0.0]"], 0.25)
        self.assertGreater(preds["[0.0, 1.0]"], 0.75)
        self.assertGreater(preds["[1.0, 0.0]"], 0.75)
        self.assertLess(preds["[1.0, 1.0]"], 0.25)

    def test_translation_and_coding_helper(self) -> None:
        tr = Translator()
        self.assertEqual(tr.translate("thank you", "bn")["translation"], "ধন্যবাদ")
        self.assertEqual(tr.translate("thank you", "zh")["translation"], "谢谢")

        helper = PythonHelper()
        ok = helper.assist("def hello():\n    return 1")
        self.assertIn("Valid Python syntax", ok)
        err = helper.assist("I got a KeyError in Python")
        self.assertIn("Keyerror", err)


if __name__ == "__main__":
    unittest.main()
