"""Configuration for Strategy Agent."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


class StrategySettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    database_path: Path = Field(default=Path("database/innovation.db"), description="Existing SQLite database path.")
    faiss_index_path: Path = Field(default=Path("database/faiss.index"), description="Existing read-only FAISS index path.")
    minimum_evidence_required: int = Field(default=1, ge=1, description="Minimum Discovery evidence items required.")
    minimum_opportunities_required: int = Field(default=1, ge=1, description="Minimum GapFinder opportunities required.")
    minimum_risks_required: int = Field(default=1, ge=0, description="Minimum Critic risks required.")


@lru_cache
def get_settings() -> StrategySettings:
    """Return cached Strategy settings."""

    return StrategySettings(
        database_path=Path(os.getenv("STRATEGY_DATABASE_PATH", os.getenv("DISCOVERY_DATABASE_PATH", "database/innovation.db"))),
        faiss_index_path=Path(os.getenv("STRATEGY_FAISS_INDEX_PATH", os.getenv("DISCOVERY_FAISS_INDEX_PATH", "database/faiss.index"))),
        minimum_evidence_required=int(os.getenv("STRATEGY_MINIMUM_EVIDENCE_REQUIRED", "1")),
        minimum_opportunities_required=int(os.getenv("STRATEGY_MINIMUM_OPPORTUNITIES_REQUIRED", "1")),
        minimum_risks_required=int(os.getenv("STRATEGY_MINIMUM_RISKS_REQUIRED", "1")),
    )

