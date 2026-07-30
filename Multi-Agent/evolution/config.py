"""Configuration for Evolution Agent."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


class EvolutionSettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    database_path: Path = Field(default=Path("database/innovation.db"), description="Existing SQLite database path.")
    faiss_index_path: Path = Field(default=Path("database/faiss.index"), description="Existing read-only FAISS index path.")
    minimum_evidence_required: int = Field(default=1, ge=1, description="Minimum evidence items required per claim.")
    minimum_opportunities_required: int = Field(default=1, ge=1, description="Minimum GapFinder opportunities required.")


@lru_cache
def get_settings() -> EvolutionSettings:
    """Return cached Evolution settings."""

    return EvolutionSettings(
        database_path=Path(os.getenv("EVOLUTION_DATABASE_PATH", os.getenv("DISCOVERY_DATABASE_PATH", "database/innovation.db"))),
        faiss_index_path=Path(os.getenv("EVOLUTION_FAISS_INDEX_PATH", os.getenv("DISCOVERY_FAISS_INDEX_PATH", "database/faiss.index"))),
        minimum_evidence_required=int(os.getenv("EVOLUTION_MINIMUM_EVIDENCE_REQUIRED", "1")),
        minimum_opportunities_required=int(os.getenv("EVOLUTION_MINIMUM_OPPORTUNITIES_REQUIRED", "1")),
    )
