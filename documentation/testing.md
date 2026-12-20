# AURELORA AI — Testing Guide

Run the full automated unit test suite from inside `AURELORA_AI/`:

```bash
python3 -m unittest discover -s tests -v
```

Test coverage modules:
- `tests/test_core.py` — End-to-end controller routing, unknown honesty, commands, status snapshot.
- `tests/test_language.py` — Normalization (including Bangla digits), tokenization, language detection (bn/en/zh), grammar/entity extraction, intent detection.
- `tests/test_memory.py` — Short-term deque, long-term CRUD, credential blocking, context tracking.
- `tests/test_reasoning.py` — Blueprint example (`If A = 10 and B = 20, calculate A + B`), linear equations, arithmetic, percentages, unit conversion, contradiction detection, forward-chaining inference.
- `tests/test_learning.py` — Dataset validator, Naive Bayes trainer/evaluator, Phase 10 XOR neural network convergence, translation & coding AST safety.
