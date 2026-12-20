# AURELORA AI — Development Guide

## Design Rules
- Keep core modules strictly Python 3 standard library.
- Test every module independently with `python3 -m unittest discover -s tests -v`.
- Never store passwords, PINs, OTPs, or secret keys in source code or memory.
- Always back up `storage/knowledge/` and `storage/memory/` before bulk updates.
- Never confuse rule-based modules or the tiny XOR MLP with a general-purpose LLM.

## Adding New Knowledge or Training Data
1. Add verified facts to `datasets/knowledge/seed_facts.json` (with `source` and `verification_status`).
2. Add labeled examples to `datasets/conversations/intent_examples.json` following the schema:
   `{"input": "...", "intent": "...", "language": "en|bn|zh", "expected_response": "...", "topic": "..."}`
3. Run `/train` inside AURELORA AI to validate and retrain `models/intent/intent_model_v1.json`.
