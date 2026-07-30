"""SQLite persistence for Consensus & Innovation Advisor."""

import json
import sqlite3
from pathlib import Path

from agents.consensus.schema import (
    ConsensusOutput,
    FinalOptimizedProject,
    ImprovementMetric,
    InnovationOpportunity,
)


class ConsensusDatabase:
    """SQLite persistence for consensus and innovation recommendations."""

    def __init__(self, path: Path) -> None:
        self.path = path
        if not self.path.exists():
            raise FileNotFoundError(f"SQLite database does not exist: {self.path}")
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Create a SQLite connection."""

        return sqlite3.connect(self.path)

    def initialize(self) -> None:
        """Create Consensus tables in the existing database."""

        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS consensus (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    consensus_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS innovation_recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    recommendation_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS optimized_projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    optimized_title TEXT NOT NULL,
                    project_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS improvement_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    metric_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def save(
        self,
        request_id: str,
        output: ConsensusOutput,
        opportunities: list[InnovationOpportunity],
        optimized_project: FinalOptimizedProject,
        metrics: list[ImprovementMetric],
    ) -> None:
        """Persist Consensus outputs."""

        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO consensus (request_id, recommendation, consensus_json)
                VALUES (?, ?, ?)
                """,
                (
                    request_id,
                    output.executive_recommendation.decision,
                    json.dumps(
                        {
                            "opinion_matrix": [item.model_dump(mode="json") for item in output.opinion_matrix],
                            "agreement_matrix": [item.model_dump(mode="json") for item in output.agreement_matrix],
                            "conflict_matrix": [item.model_dump(mode="json") for item in output.conflict_matrix],
                            "conflict_resolutions": [item.model_dump(mode="json") for item in output.conflict_resolutions],
                        }
                    ),
                ),
            )
            conn.executemany(
                """
                INSERT INTO innovation_recommendations (request_id, title, priority, recommendation_json)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (request_id, item.title, item.priority, json.dumps(item.model_dump(mode="json")))
                    for item in opportunities
                ],
            )
            conn.execute(
                """
                INSERT INTO optimized_projects (request_id, optimized_title, project_json)
                VALUES (?, ?, ?)
                """,
                (request_id, optimized_project.optimized_title, json.dumps(optimized_project.model_dump(mode="json"))),
            )
            conn.executemany(
                """
                INSERT INTO improvement_metrics (request_id, category, score, metric_json)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (request_id, item.category, item.score, json.dumps(item.model_dump(mode="json")))
                    for item in metrics
                ],
            )
