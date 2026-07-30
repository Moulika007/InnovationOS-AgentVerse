"""SQLite cache and persistence for Discovery Agent."""

import json
import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Iterable

from agents.discovery.schema import EvidenceItem, SearchMetadata


class DiscoveryDatabase:
    """SQLite persistence for search history, evidence, API logs, and source errors."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Create a SQLite connection."""

        return sqlite3.connect(self.path)

    def initialize(self) -> None:
        """Create required MVP tables automatically."""

        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS search_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    claim_id TEXT NOT NULL,
                    query TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    searched_at TEXT NOT NULL,
                    result_count INTEGER NOT NULL,
                    cached INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS claims (
                    claim_id TEXT PRIMARY KEY,
                    text TEXT NOT NULL,
                    metadata_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS evidence (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    claim_id TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    url TEXT NOT NULL,
                    similarity_score REAL NOT NULL,
                    retrieved_date TEXT NOT NULL,
                    embedding_id TEXT NOT NULL,
                    metadata_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS api_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_type TEXT NOT NULL,
                    query TEXT NOT NULL,
                    requested_at TEXT NOT NULL,
                    result_count INTEGER NOT NULL,
                    error TEXT
                );
                CREATE TABLE IF NOT EXISTS source_errors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    claim_id TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    query TEXT NOT NULL,
                    error TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def cache_is_fresh(self, claim_id: str, ttl_hours: int) -> bool:
        """Return whether a claim has fresh cached evidence."""

        cutoff = datetime.now(timezone.utc) - timedelta(hours=ttl_hours)
        with self.connect() as conn:
            row = conn.execute(
                "SELECT MAX(retrieved_date) FROM evidence WHERE claim_id = ?",
                (claim_id,),
            ).fetchone()
        if not row or not row[0]:
            return False
        return datetime.fromisoformat(row[0]) >= cutoff

    def load_evidence(self, claim_id: str) -> list[EvidenceItem]:
        """Load cached evidence for a claim."""

        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT claim_id, source_type, title, description, url, similarity_score,
                       retrieved_date, embedding_id, metadata_json
                FROM evidence
                WHERE claim_id = ?
                ORDER BY similarity_score DESC
                """,
                (claim_id,),
            ).fetchall()
        return [
            EvidenceItem(
                claim_id=row[0],
                source_type=row[1],
                title=row[2],
                description=row[3],
                url=row[4],
                similarity_score=row[5],
                retrieved_at=row[6],
                embedding_id=row[7],
                metadata=json.loads(row[8]),
            )
            for row in rows
        ]

    def save_claim(self, claim_id: str, text: str, metadata: dict) -> None:
        """Upsert a claim. Invalidate cached evidence if the claim text has changed."""

        with self.connect() as conn:
            # Check if claim text has changed to invalidate stale cached evidence
            row = conn.execute(
                "SELECT text FROM claims WHERE claim_id = ?",
                (claim_id,),
            ).fetchone()
            if row and row[0] != text:
                conn.execute(
                    "DELETE FROM evidence WHERE claim_id = ?",
                    (claim_id,),
                )

            conn.execute(
                """
                INSERT INTO claims (claim_id, text, metadata_json)
                VALUES (?, ?, ?)
                ON CONFLICT(claim_id) DO UPDATE SET text = excluded.text, metadata_json = excluded.metadata_json
                """,
                (claim_id, text, json.dumps(metadata)),
            )

    def save_evidence(self, items: Iterable[EvidenceItem]) -> None:
        """Persist evidence items."""

        with self.connect() as conn:
            conn.executemany(
                """
                INSERT INTO evidence
                (claim_id, source_type, title, description, url, similarity_score, retrieved_date, embedding_id, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        item.claim_id,
                        item.source_type,
                        item.title,
                        item.description,
                        str(item.url),
                        item.similarity_score,
                        item.retrieved_at,
                        item.embedding_id,
                        json.dumps(item.metadata),
                    )
                    for item in items
                ],
            )

    def log_api(self, metadata: SearchMetadata) -> None:
        """Persist an API log row."""

        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO api_logs (source_type, query, requested_at, result_count, error)
                VALUES (?, ?, ?, ?, ?)
                """,
                (metadata.source_type, metadata.query, metadata.requested_at, metadata.result_count, metadata.error),
            )

    def log_search_history(self, claim_id: str, metadata: SearchMetadata) -> None:
        """Persist search history."""

        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO search_history (claim_id, query, source_type, searched_at, result_count, cached)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (claim_id, metadata.query, metadata.source_type, metadata.requested_at, metadata.result_count, int(metadata.cached)),
            )

    def log_source_error(self, claim_id: str, metadata: SearchMetadata) -> None:
        """Persist a source error."""

        if not metadata.error:
            return
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO source_errors (claim_id, source_type, query, error, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (claim_id, metadata.source_type, metadata.query, metadata.error, metadata.requested_at),
            )

