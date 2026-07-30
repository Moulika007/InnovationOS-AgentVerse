"""SQLite persistence for ReportForge reports."""

import json
import sqlite3
from pathlib import Path

from agents.reportforge.schema import ReportForgeOutput


class ReportForgeDatabase:
    """SQLite persistence for final audit reports and generated artifacts."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Create a SQLite connection."""

        return sqlite3.connect(self.path)

    def initialize(self) -> None:
        """Create ReportForge tables."""

        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS reportforge_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    project_title TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    report_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS reportforge_artifacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    artifact_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def save(self, output: ReportForgeOutput) -> None:
        """Persist the report and its generated document formats."""

        title = output.executive_summary.get("solution", output.original_project_snapshot.get("title", "Innovation Report"))
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO reportforge_reports
                (request_id, project_title, recommendation, confidence, report_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (output.request_id, title, output.executive_recommendation, output.confidence, output.model_dump_json()),
            )
            conn.executemany(
                """
                INSERT INTO reportforge_artifacts (request_id, artifact_type, content)
                VALUES (?, ?, ?)
                """,
                [
                    (output.request_id, "markdown", output.documents.markdown),
                    (output.request_id, "html", output.documents.html),
                    (output.request_id, "json", json.dumps(output.documents.json_payload)),
                    (output.request_id, "mermaid", output.documents.mermaid),
                    (output.request_id, "pdf_outline", json.dumps(output.documents.pdf_outline)),
                    (output.request_id, "ppt_outline", json.dumps(output.documents.ppt_outline)),
                ],
            )
