"""SQLite persistence for GapFinder Agent."""

import json
import sqlite3
from pathlib import Path
from typing import Iterable

from agents.gapfinder.schema import Coverage, GapAnalysis, Opportunity


class GapFinderDatabase:
    """SQLite persistence for coverage, gaps, and opportunities."""

    def __init__(self, path: Path) -> None:
        self.path = path
        if not self.path.exists():
            raise FileNotFoundError(f"SQLite database does not exist: {self.path}")
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Create a SQLite connection."""

        return sqlite3.connect(self.path)

    def initialize(self) -> None:
        """Create GapFinder tables in the existing database."""

        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS coverage_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    claim_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    similarity_band TEXT NOT NULL,
                    top_similarity_score REAL NOT NULL,
                    average_similarity_score REAL NOT NULL,
                    similar_matches INTEGER NOT NULL,
                    total_evidence INTEGER NOT NULL,
                    coverage_ratio REAL NOT NULL,
                    rationale TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS gap_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    claim_id TEXT NOT NULL,
                    claim_text TEXT NOT NULL,
                    analysis_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS opportunities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    claim_id TEXT NOT NULL,
                    statement TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    priority TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    opportunity_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def save(self, request_id: str, analyses: Iterable[GapAnalysis]) -> None:
        """Persist GapFinder analyses."""

        rows = list(analyses)
        with self.connect() as conn:
            conn.executemany(
                """
                INSERT INTO coverage_analysis
                (request_id, claim_id, status, similarity_band, top_similarity_score, average_similarity_score,
                 similar_matches, total_evidence, coverage_ratio, rationale)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [self._coverage_row(request_id, analysis.coverage) for analysis in rows],
            )
            conn.executemany(
                """
                INSERT INTO gap_analysis (request_id, claim_id, claim_text, analysis_json)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        analysis.claim_id,
                        analysis.claim_text,
                        json.dumps(analysis.model_dump(mode="json")),
                    )
                    for analysis in rows
                ],
            )
            conn.executemany(
                """
                INSERT INTO opportunities
                (request_id, claim_id, statement, score, priority, confidence, opportunity_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [self._opportunity_row(request_id, analysis.opportunity) for analysis in rows],
            )

    def _coverage_row(self, request_id: str, coverage: Coverage) -> tuple:
        return (
            request_id,
            coverage.claim_id,
            coverage.status,
            coverage.similarity_band,
            coverage.top_similarity_score,
            coverage.average_similarity_score,
            coverage.similar_matches,
            coverage.total_evidence,
            coverage.coverage_ratio,
            coverage.rationale,
        )

    def _opportunity_row(self, request_id: str, opportunity: Opportunity) -> tuple:
        return (
            request_id,
            opportunity.claim_id,
            opportunity.statement,
            opportunity.score.score,
            opportunity.priority.level,
            opportunity.confidence,
            json.dumps(opportunity.model_dump(mode="json")),
        )
