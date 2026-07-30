"""Configuration for Critic Agent."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


class CriticSettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    database_path: Path = Field(default=Path("database/innovation.db"), description="Existing SQLite database path.")
    faiss_index_path: Path = Field(default=Path("database/faiss.index"), description="Existing read-only FAISS index path.")
    minimum_evidence_required: int = Field(default=1, ge=1, description="Minimum Discovery evidence items required.")
    minimum_recommendations_required: int = Field(default=1, ge=1, description="Minimum Evolution recommendations required.")


@lru_cache
def get_settings() -> CriticSettings:
    """Return cached Critic settings."""

    return CriticSettings(
        database_path=Path(os.getenv("CRITIC_DATABASE_PATH", os.getenv("DISCOVERY_DATABASE_PATH", "database/innovation.db"))),
        faiss_index_path=Path(os.getenv("CRITIC_FAISS_INDEX_PATH", os.getenv("DISCOVERY_FAISS_INDEX_PATH", "database/faiss.index"))),
        minimum_evidence_required=int(os.getenv("CRITIC_MINIMUM_EVIDENCE_REQUIRED", "1")),
        minimum_recommendations_required=int(os.getenv("CRITIC_MINIMUM_RECOMMENDATIONS_REQUIRED", "1")),
    )
