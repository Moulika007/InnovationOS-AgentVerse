"""Configuration for Discovery Agent."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


class DiscoverySettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    github_token: str | None = Field(default=None, description="Optional GitHub personal access token.")
    patentsview_api_key: str | None = Field(default=None, description="Optional free PatentsView API key.")
    contact_email: str | None = Field(default=None, description="Optional email for polite-pool APIs such as OpenAlex/Crossref.")
    database_path: Path = Field(default=Path("database/innovation.db"), description="SQLite database path.")
    faiss_index_path: Path = Field(default=Path("database/faiss.index"), description="FAISS index path.")
    cache_ttl_hours: int = Field(default=24, description="Cache duration for repeated claim searches.")
    request_timeout_seconds: float = Field(default=4.0, description="External API timeout.")
    max_results_per_source: int = Field(default=5, description="Maximum normalized results per source.")
    embedding_model_name: str = Field(default="all-MiniLM-L6-v2", description="Local sentence-transformers model.")


@lru_cache
def get_settings() -> DiscoverySettings:
    """Return cached Discovery settings."""

    return DiscoverySettings(
        github_token=os.getenv("GITHUB_TOKEN") or None,
        patentsview_api_key=os.getenv("PATENTSVIEW_API_KEY") or None,
        contact_email=os.getenv("DISCOVERY_CONTACT_EMAIL") or None,
        database_path=Path(os.getenv("DISCOVERY_DATABASE_PATH", "database/innovation.db")),
        faiss_index_path=Path(os.getenv("DISCOVERY_FAISS_INDEX_PATH", "database/faiss.index")),
        cache_ttl_hours=int(os.getenv("DISCOVERY_CACHE_TTL_HOURS", "24")),
        request_timeout_seconds=float(os.getenv("DISCOVERY_REQUEST_TIMEOUT_SECONDS", "4")),
        max_results_per_source=int(os.getenv("DISCOVERY_MAX_RESULTS_PER_SOURCE", "5")),
        embedding_model_name=os.getenv("DISCOVERY_EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2"),
    )
