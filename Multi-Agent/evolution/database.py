"""SQLite persistence for Evolution Agent."""

import json
import sqlite3
from pathlib import Path

from agents.evolution.schema import (
    ArchitectureRecommendation,
    EvolutionVersion,
    FeatureRecommendation,
    TechnologyRecommendation,
)


class EvolutionDatabase:
    """SQLite persistence for Evolution outputs."""

    def __init__(self, path: Path) -> None:
        self.path = path
        if not self.path.exists():
            raise FileNotFoundError(f"SQLite database does not exist: {self.path}")
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Create a SQLite connection."""

        return sqlite3.connect(self.path)

    def initialize(self) -> None:
        """Create Evolution tables in the existing database."""

        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS evolution_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    version TEXT NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    version_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS feature_recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    feature TEXT NOT NULL,
                    action TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    recommendation_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS technology_recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    area TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    recommendation_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS architecture_recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    complexity TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    recommendation_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def save(
        self,
        request_id: str,
        versions: list[EvolutionVersion],
        feature_changes: list[FeatureRecommendation],
        technology_changes: list[TechnologyRecommendation],
        architecture_changes: list[ArchitectureRecommendation],
    ) -> None:
        """Persist Evolution recommendation records."""

        with self.connect() as conn:
            conn.executemany(
                """
                INSERT INTO evolution_versions (request_id, version, name, description, priority, version_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        item.version,
                        item.name,
                        item.description,
                        item.priority.level,
                        json.dumps(item.model_dump(mode="json")),
                    )
                    for item in versions
                ],
            )
            conn.executemany(
                """
                INSERT INTO feature_recommendations (request_id, feature, action, priority, recommendation_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        item.feature,
                        item.action,
                        item.priority.level,
                        json.dumps(item.model_dump(mode="json")),
                    )
                    for item in feature_changes
                ],
            )
            conn.executemany(
                """
                INSERT INTO technology_recommendations (request_id, area, priority, recommendation_json)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        item.area,
                        item.priority.level,
                        json.dumps(item.model_dump(mode="json")),
                    )
                    for item in technology_changes
                ],
            )
            conn.executemany(
                """
                INSERT INTO architecture_recommendations (request_id, complexity, priority, recommendation_json)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        request_id,
                        item.complexity,
                        item.priority.level,
                        json.dumps(item.model_dump(mode="json")),
                    )
                    for item in architecture_changes
                ],
            )
