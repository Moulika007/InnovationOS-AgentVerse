"""Configuration for ReportForge."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


class ReportForgeSettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    database_path: Path = Field(default=Path("database/innovation.db"), description="SQLite database path.")
    max_change_log_items: int = Field(default=24, ge=1, description="Maximum change-log rows to emit.")


@lru_cache
def get_settings() -> ReportForgeSettings:
    """Return cached ReportForge settings."""

    return ReportForgeSettings(
        database_path=Path(os.getenv("REPORTFORGE_DATABASE_PATH", os.getenv("DISCOVERY_DATABASE_PATH", "database/innovation.db"))),
        max_change_log_items=int(os.getenv("REPORTFORGE_MAX_CHANGE_LOG_ITEMS", "24")),
    )

