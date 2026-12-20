"""SQLite knowledge database with topic, source, date, and verification tracking."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class KnowledgeDatabase:
    """Stores structured facts offline in a lightweight SQLite database."""

    def __init__(self, db_path: str = "storage/knowledge/aurelora_knowledge.db") -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    language TEXT NOT NULL DEFAULT 'en',
                    keywords TEXT NOT NULL DEFAULT '',
                    source TEXT NOT NULL,
                    verification_status TEXT NOT NULL DEFAULT 'verified',
                    confidence REAL NOT NULL DEFAULT 0.9,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_facts_topic ON facts(topic)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_facts_lang ON facts(language)")
            conn.commit()

    def add_fact(
        self,
        topic: str,
        question: str,
        answer: str,
        source: str,
        language: str = "en",
        keywords: str = "",
        verification_status: str = "verified",
        confidence: float = 0.9,
    ) -> int:
        created_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                SELECT id FROM facts WHERE lower(question) = lower(?) AND language = ?
                """,
                (question.strip(), language),
            )
            existing = cur.fetchone()
            if existing:
                return int(existing["id"])
            cur = conn.execute(
                """
                INSERT INTO facts (topic, question, answer, language, keywords, source, verification_status, confidence, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    topic.strip(),
                    question.strip(),
                    answer.strip(),
                    language.strip(),
                    keywords.strip(),
                    source.strip(),
                    verification_status.strip(),
                    float(confidence),
                    created_at,
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def all_facts(self, topic: Optional[str] = None, language: Optional[str] = None) -> List[Dict[str, Any]]:
        query = "SELECT * FROM facts WHERE 1=1"
        params: List[Any] = []
        if topic:
            query += " AND lower(topic) = lower(?)"
            params.append(topic)
        if language:
            query += " AND language = ?"
            params.append(language)
        query += " ORDER BY id ASC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]

    def count_facts(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM facts").fetchone()
        return int(row["cnt"]) if row else 0

    def delete_fact(self, fact_id: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM facts WHERE id = ?", (fact_id,))
            conn.commit()
            return cur.rowcount > 0

    def seed_from_list(self, facts: List[Dict[str, Any]]) -> int:
        inserted = 0
        for item in facts:
            before = self.count_facts()
            self.add_fact(
                topic=item.get("topic", "general"),
                question=item.get("question", ""),
                answer=item.get("answer", ""),
                source=item.get("source", "aurelora_builtin_seed"),
                language=item.get("language", "en"),
                keywords=item.get("keywords", ""),
                verification_status=item.get("verification_status", "verified"),
                confidence=float(item.get("confidence", 0.9)),
            )
            if self.count_facts() > before:
                inserted += 1
        return inserted
