# AURELORA AI — Architecture

Pipeline flow (matches blueprint diagram):

1. **USER INPUT** (Bangla / English / Chinese)
2. **CORE CONTROLLER** (`core/controller.py`): normalization, language detection, tokenization, grammar/entity extraction, intent routing, latency & RAM logging.
3. **INTELLIGENCE MODULES**:
   - `language/` — Text normalization, custom tokenizer, persistent vocabulary, script-weighted language detector, grammar/entity analyzer, rule + Naive Bayes intent detector.
   - `knowledge/` — SQLite fact database with topic, source, verification status, creation timestamp, and overlap retriever.
   - `memory/` — Short-term deque, persistent JSON long-term memory with credential blocking, and session context manager.
   - `reasoning/` — Contradiction detection, forward-chaining rule inference, confidence labeling (`known` / `uncertain` / `unknown`), and multi-step word problem solver.
   - `learning/` — JSON dataset manager, schema validator, from-scratch Multinomial Naive Bayes intent trainer, evaluator, and Phase 10 experimental pure-Python MLP (`neural_net.py`).
   - `mathematics/` — Safe AST-based arithmetic (no `eval()`), fractions, percentages, linear algebra solver, descriptive statistics, geometry, and unit conversions.
   - `translation/` — Offline dictionary & rule-based translator across `bn`, `en`, and `zh` with translation memory and coverage reporting.
   - `coding/` — Safe AST-based Python syntax/structure analyzer, exception explainer, and concept helper (never executes arbitrary code).
   - `voice/` — Optional Termux:API STT/TTS adapters (disabled by default).
   - `interface/` — Termux CLI (`terminal.py`), settings loader, formatting banner, plus optional `android_app.py` Kivy UI.
4. **RESPONSE GENERATOR** (`conversation/`): calm, friendly, analytical female-oriented digital presentation with explicit epistemic honesty (`known` / `uncertain` / `unknown`).
