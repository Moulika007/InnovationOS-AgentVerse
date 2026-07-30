"""SQLite persistence for Critic Agent."""

import json
import sqlite3
from pathlib import Path

from agents.critic.schema import ArchitectureReview, Mitigation, ReadinessScore, Risk


class CriticDatabase:
    """SQLite persistence for risk analysis, mitigations, readiness scores, and architecture reviews."""

    def __init__(self, path: Path) -> None:
        self.path = path
        if not self.path.exists():
            raise FileNotFoundError(f"SQLite database does not exist: {self.path}")
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Create a SQLite connection."""

        return sqlite3.connect(self.path)

    def initialize(self) -> None:
        """Create Critic tables in the existing database."""

        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS risk_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    risk_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    title TEXT NOT NULL,
                    risk_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS mitigation_plan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    risk_id TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    mitigation_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS readiness_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    dimension TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    score_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS architecture_reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    risk_level TEXT NOT NULL,
                    review_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def save(
        self,
        request_id: str,
        risks: list[Risk],
        mitigations: list[Mitigation],
        readiness_scores: list[ReadinessScore],
        architecture_review: ArchitectureReview,
    ) -> None:
        """Persist Critic outputs."""

        with self.connect() as conn:
            conn.executemany(
                """
                INSERT INTO risk_analysis (request_id, risk_id, category, severity, title, risk_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        risk.id,
                        risk.category,
                        risk.severity,
                        risk.title,
                        json.dumps(risk.model_dump(mode="json")),
                    )
                    for risk in risks
                ],
            )
            conn.executemany(
                """
                INSERT INTO mitigation_plan (request_id, risk_id, priority, mitigation_json)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        item.risk_id,
                        item.priority,
                        json.dumps(item.model_dump(mode="json")),
                    )
                    for item in mitigations
                ],
            )
            conn.executemany(
                """
                INSERT INTO readiness_scores (request_id, dimension, score, score_json)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        item.dimension,
                        item.score,
                        json.dumps(item.model_dump(mode="json")),
                    )
                    for item in readiness_scores
                ],
            )
            conn.execute(
                """
                INSERT INTO architecture_reviews (request_id, risk_level, review_json)
                VALUES (?, ?, ?)
                """,
                (request_id, architecture_review.risk_level, json.dumps(architecture_review.model_dump(mode="json"))),
            )
