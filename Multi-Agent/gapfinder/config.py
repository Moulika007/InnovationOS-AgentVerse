"""Configuration for GapFinder Agent."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


class GapFinderSettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    database_path: Path = Field(default=Path("database/innovation.db"), description="Existing SQLite database path.")
    faiss_index_path: Path = Field(default=Path("database/faiss.index"), description="Existing FAISS index path.")
    high_similarity_threshold: float = Field(default=0.78, ge=0.0, le=1.0, description="High similarity cutoff.")
    medium_similarity_threshold: float = Field(default=0.5, ge=0.0, le=1.0, description="Medium similarity cutoff.")
    minimum_evidence_required: int = Field(default=1, ge=1, description="Minimum evidence items required per claim.")


@lru_cache
def get_settings() -> GapFinderSettings:
    """Return cached GapFinder settings."""

    return GapFinderSettings(
        database_path=Path(os.getenv("GAPFINDER_DATABASE_PATH", os.getenv("DISCOVERY_DATABASE_PATH", "database/innovation.db"))),
        faiss_index_path=Path(os.getenv("GAPFINDER_FAISS_INDEX_PATH", os.getenv("DISCOVERY_FAISS_INDEX_PATH", "database/faiss.index"))),
        high_similarity_threshold=float(os.getenv("GAPFINDER_HIGH_SIMILARITY_THRESHOLD", "0.78")),
        medium_similarity_threshold=float(os.getenv("GAPFINDER_MEDIUM_SIMILARITY_THRESHOLD", "0.5")),
        minimum_evidence_required=int(os.getenv("GAPFINDER_MINIMUM_EVIDENCE_REQUIRED", "1")),
    )
