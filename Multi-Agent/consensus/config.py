"""Configuration for Consensus & Innovation Advisor."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


class ConsensusSettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    database_path: Path = Field(default=Path("database/innovation.db"), description="Existing SQLite database path.")
    faiss_index_path: Path = Field(default=Path("database/faiss.index"), description="Existing read-only FAISS index path.")
    minimum_opinions_required: int = Field(default=5, ge=1, description="Minimum opinions required for consensus.")
    minimum_shared_memory_sections: int = Field(default=4, ge=1, description="Minimum downstream shared-memory sections required.")


@lru_cache
def get_settings() -> ConsensusSettings:
    """Return cached Consensus settings."""

    return ConsensusSettings(
        database_path=Path(os.getenv("CONSENSUS_DATABASE_PATH", os.getenv("DISCOVERY_DATABASE_PATH", "database/innovation.db"))),
        faiss_index_path=Path(os.getenv("CONSENSUS_FAISS_INDEX_PATH", os.getenv("DISCOVERY_FAISS_INDEX_PATH", "database/faiss.index"))),
        minimum_opinions_required=int(os.getenv("CONSENSUS_MINIMUM_OPINIONS_REQUIRED", "5")),
        minimum_shared_memory_sections=int(os.getenv("CONSENSUS_MINIMUM_SHARED_MEMORY_SECTIONS", "4")),
    )

