"""SQLite persistence for Strategy Agent."""

import json
import sqlite3
from pathlib import Path

from agents.strategy.schema import ArchitecturePlan, DeploymentPlan, DevelopmentTask, RoadmapPhase, TeamPlan


class StrategyDatabase:
    """SQLite persistence for Strategy outputs."""

    def __init__(self, path: Path) -> None:
        self.path = path
        if not self.path.exists():
            raise FileNotFoundError(f"SQLite database does not exist: {self.path}")
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Create a SQLite connection."""

        return sqlite3.connect(self.path)

    def initialize(self) -> None:
        """Create Strategy tables in the existing database."""

        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS architecture_plan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    high_level_architecture TEXT NOT NULL,
                    plan_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS roadmap (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    phase TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    phase_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS development_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    area TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    task_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS deployment_plan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    plan_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS team_plan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    minimum_team_size INTEGER NOT NULL,
                    plan_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def save(
        self,
        request_id: str,
        architecture: ArchitecturePlan,
        roadmap: list[RoadmapPhase],
        tasks: list[DevelopmentTask],
        deployment: DeploymentPlan,
        team: TeamPlan,
    ) -> None:
        """Persist Strategy output records."""

        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO architecture_plan (request_id, high_level_architecture, plan_json)
                VALUES (?, ?, ?)
                """,
                (request_id, architecture.high_level_architecture, json.dumps(architecture.model_dump(mode="json"))),
            )
            conn.executemany(
                """
                INSERT INTO roadmap (request_id, phase, difficulty, phase_json)
                VALUES (?, ?, ?, ?)
                """,
                [(request_id, item.phase, item.difficulty, json.dumps(item.model_dump(mode="json"))) for item in roadmap],
            )
            conn.executemany(
                """
                INSERT INTO development_tasks (request_id, task_id, area, priority, task_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (request_id, item.id, item.area, item.priority, json.dumps(item.model_dump(mode="json")))
                    for item in tasks
                ],
            )
            conn.execute(
                """
                INSERT INTO deployment_plan (request_id, plan_json)
                VALUES (?, ?)
                """,
                (request_id, json.dumps(deployment.model_dump(mode="json"))),
            )
            conn.execute(
                """
                INSERT INTO team_plan (request_id, minimum_team_size, plan_json)
                VALUES (?, ?, ?)
                """,
                (request_id, team.minimum_team_size, json.dumps(team.model_dump(mode="json"))),
            )
