"""Phase 10: Tiny experimental neural network implemented from scratch in pure Python.

Note: This is a small educational MLP (forward + backpropagation) for experiments
like XOR classification on an ARM64 Android phone. It is NOT a general-purpose LLM.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Tuple


def _sigmoid(x: float) -> float:
    x = max(-500.0, min(500.0, x))
    return 1.0 / (1.0 + math.exp(-x))


def _sigmoid_deriv(y: float) -> float:
    return y * (1.0 - y)


class TinyNeuralNetwork:
    """2-layer MLP with sigmoid activation and backpropagation (zero dependencies)."""

    def __init__(self, input_size: int, hidden_size: int, output_size: int, seed: int = 42) -> None:
        rng = random.Random(seed)
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size

        self.w_ih = [[rng.uniform(-1.0, 1.0) for _ in range(input_size)] for _ in range(hidden_size)]
        self.b_h = [rng.uniform(-0.5, 0.5) for _ in range(hidden_size)]
        self.w_ho = [[rng.uniform(-1.0, 1.0) for _ in range(hidden_size)] for _ in range(output_size)]
        self.b_o = [rng.uniform(-0.5, 0.5) for _ in range(output_size)]

    def forward(self, inputs: List[float]) -> Tuple[List[float], List[float]]:
        hidden = [
            _sigmoid(sum(w * x for w, x in zip(row, inputs)) + b)
            for row, b in zip(self.w_ih, self.b_h)
        ]
        outputs = [
            _sigmoid(sum(w * h for w, h in zip(row, hidden)) + b)
            for row, b in zip(self.w_ho, self.b_o)
        ]
        return hidden, outputs

    def predict(self, inputs: List[float]) -> List[float]:
        _, outputs = self.forward(inputs)
        return outputs

    def train(
        self,
        samples: List[Tuple[List[float], List[float]]],
        epochs: int = 2000,
        learning_rate: float = 0.5,
    ) -> Dict[str, float]:
        final_loss = 0.0
        for _ in range(epochs):
            total_loss = 0.0
            for x, target in samples:
                hidden, outputs = self.forward(x)

                # Output layer error & gradient
                out_errors = [t - o for t, o in zip(target, outputs)]
                total_loss += sum(e * e for e in out_errors) * 0.5
                out_deltas = [e * _sigmoid_deriv(o) for e, o in zip(out_errors, outputs)]

                # Hidden layer error & gradient
                hidden_deltas = []
                for h_idx in range(self.hidden_size):
                    err = sum(out_deltas[o_idx] * self.w_ho[o_idx][h_idx] for o_idx in range(self.output_size))
                    hidden_deltas.append(err * _sigmoid_deriv(hidden[h_idx]))

                # Update weights hidden -> output
                for o_idx in range(self.output_size):
                    for h_idx in range(self.hidden_size):
                        self.w_ho[o_idx][h_idx] += learning_rate * out_deltas[o_idx] * hidden[h_idx]
                    self.b_o[o_idx] += learning_rate * out_deltas[o_idx]

                # Update weights input -> hidden
                for h_idx in range(self.hidden_size):
                    for i_idx in range(self.input_size):
                        self.w_ih[h_idx][i_idx] += learning_rate * hidden_deltas[h_idx] * x[i_idx]
                    self.b_h[h_idx] += learning_rate * hidden_deltas[h_idx]

            final_loss = total_loss / max(len(samples), 1)
        return {"epochs": float(epochs), "final_loss": round(final_loss, 6)}


def run_xor_experiment() -> Dict[str, object]:
    """Quick self-contained verification experiment on the XOR problem."""
    nn = TinyNeuralNetwork(input_size=2, hidden_size=4, output_size=1, seed=42)
    data = [
        ([0.0, 0.0], [0.0]),
        ([0.0, 1.0], [1.0]),
        ([1.0, 0.0], [1.0]),
        ([1.0, 1.0], [0.0]),
    ]
    metrics = nn.train(data, epochs=3000, learning_rate=0.6)
    predictions = {str(x): round(nn.predict(x)[0], 3) for x, _ in data}
    return {"note": "Experimental tiny neural network (XOR)", "metrics": metrics, "predictions": predictions}
