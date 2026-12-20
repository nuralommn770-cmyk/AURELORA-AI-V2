"""Training data validator enforcing AURELORA dataset schema."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple


class DatasetValidator:
    """Validates examples before training or trusted knowledge import."""

    _REQUIRED_KEYS = {"input", "intent", "language"}
    _VALID_LANGS = {"bn", "en", "zh"}

    def validate_record(self, record: Dict[str, Any]) -> Tuple[bool, str]:
        if not isinstance(record, dict):
            return False, "record_not_dict"
        missing = self._REQUIRED_KEYS - set(record.keys())
        if missing:
            return False, f"missing_keys:{','.join(sorted(missing))}"
        if not str(record.get("input", "")).strip():
            return False, "empty_input"
        if not str(record.get("intent", "")).strip():
            return False, "empty_intent"
        if record.get("language") not in self._VALID_LANGS:
            return False, f"unsupported_language:{record.get('language')}"
        return True, "ok"

    def filter_valid(self, records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        valid: List[Dict[str, Any]] = []
        rejected: List[Dict[str, Any]] = []
        for idx, rec in enumerate(records):
            ok, reason = self.validate_record(rec)
            if ok:
                valid.append(rec)
            else:
                rejected.append({"index": idx, "reason": reason})
        return valid, rejected
