"""Unit tests for the multilingual language engine."""

import unittest

from language.detector import LanguageDetector
from language.grammar import GrammarAnalyzer
from language.intent import IntentDetector
from language.normalizer import TextNormalizer
from language.tokenizer import Tokenizer


class TestLanguageEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.norm = TextNormalizer()
        self.tok = Tokenizer()
        self.det = LanguageDetector()
        self.gram = GrammarAnalyzer()
        self.intent = IntentDetector()

    def test_normalizer_and_bangla_digits(self) -> None:
        self.assertEqual(self.norm.normalize("  Hello   World  "), "hello world")
        self.assertEqual(self.norm.normalize_digits("১০ + ২০"), "10 + 20")

    def test_multilingual_detection(self) -> None:
        self.assertEqual(self.det.detect("আমি বাংলায় কথা বলি"), "bn")
        self.assertEqual(self.det.detect("Hello world"), "en")
        self.assertEqual(self.det.detect("你好，我是朋友"), "zh")

    def test_tokenizer(self) -> None:
        tokens = self.tok.word_tokens("Hello বাংলা 你好 42")
        self.assertEqual(tokens, ["Hello", "বাংলা", "你", "好", "42"])

    def test_grammar_entities(self) -> None:
        info = self.gram.analyze("If A = 10 and B = 20, calculate A + B?", "en", ["If", "A", "=", "10"])
        self.assertTrue(info["is_question"])
        self.assertEqual(info["entities"]["assignments"], {"A": 10, "B": 20})

    def test_intent_detection(self) -> None:
        self.assertEqual(self.intent.detect("25 + 17")["intent"], "math")
        self.assertEqual(self.intent.detect("If A = 10 and B = 20, calculate A + B")["intent"], "reasoning")
        self.assertEqual(self.intent.detect("你好")["intent"], "greeting")


if __name__ == "__main__":
    unittest.main()
