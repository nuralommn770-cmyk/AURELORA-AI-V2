"""Unit tests for reasoning and mathematics engines."""

import unittest

from mathematics.arithmetic import ArithmeticEngine
from mathematics.statistics import StatisticsEngine
from reasoning.inference import InferenceEngine
from reasoning.logic import LogicEngine
from reasoning.problem_solver import ProblemSolver


class TestReasoningAndMath(unittest.TestCase):
    def setUp(self) -> None:
        self.solver = ProblemSolver()
        self.arith = ArithmeticEngine()
        self.stats = StatisticsEngine()
        self.logic = LogicEngine()
        self.inf = InferenceEngine()

    def test_variable_substitution(self) -> None:
        res = self.solver.solve("If A = 10 and B = 20, calculate A + B")
        self.assertTrue(res["ok"])
        self.assertEqual(res["result"], 30)

    def test_linear_equation(self) -> None:
        res = self.solver.solve("solve 2x + 4 = 10")
        self.assertTrue(res["ok"])
        self.assertEqual(res["result"], "x = 3")

    def test_percentage_and_conversion(self) -> None:
        self.assertEqual(self.solver.solve("15% of 200")["result"], 30.0)
        self.assertEqual(self.solver.solve("convert 100 c to f")["result"], "212.0 f")

    def test_fractions_and_stats(self) -> None:
        self.assertEqual(self.arith.add_fractions("1/2", "1/4"), "3/4")
        s = self.stats.summary([10, 20, 30])
        self.assertEqual(s["mean"], 20.0)
        self.assertEqual(s["median"], 20)

    def test_contradiction_and_inference(self) -> None:
        pairs = self.logic.detect_contradiction(["Sky is blue", "Sky is not blue"])
        self.assertEqual(len(pairs), 1)
        out = self.inf.infer(["rain", "outdoor"])
        self.assertIn("carry_umbrella", out["derived"])


if __name__ == "__main__":
    unittest.main()
