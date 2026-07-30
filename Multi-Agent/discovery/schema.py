"""Pydantic schemas for Discovery Agent."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from agents.astra.schema import AgentOutput as AstraOutput
from agents.astra.schema import Claim


SourceType = Literal[
    "github",
    "papers",
    "patents",
    "products",
    "startups",
    "government",
    "hackathon",
    "news",
    "technical_blogs",
]


class SearchMetadata(BaseModel):
    """Metadata about an external source query."""

    source_type: SourceType = Field(..., description="Source queried for evidence.")
    query: str = Field(..., description="Optimized semantic query submitted to the source.")
    requested_at: str = Field(..., description="UTC timestamp when the source was queried.")
    result_count: int = Field(..., ge=0, description="Number of normalized results returned.")
    cached: bool = Field(default=False, description="Whether results came from the local cache.")
    error: str | None = Field(default=None, description="Source error message, if the query failed.")
    rate_limited: bool = Field(default=False, description="Whether the source indicated rate limiting.")


class EvidenceItem(BaseModel):
    """Normalized evidence discovered from a real external source."""

    claim_id: str = Field(..., description="ASTRA claim ID this evidence relates to.")
    source_type: SourceType = Field(..., description="Evidence source type.")
    title: str = Field(..., description="Evidence title.")
    description: str = Field(default="", description="Short evidence description or abstract.")
    url: HttpUrl = Field(..., description="Public URL for the evidence item.")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Cosine similarity between claim context and evidence text.")
    retrieved_at: str = Field(..., description="UTC timestamp when evidence was retrieved.")
    embedding_id: str = Field(..., description="Identifier for the stored embedding.")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Source-specific metadata.")


class RepositoryResult(EvidenceItem):
    """GitHub repository evidence item."""

    source_type: Literal["github"] = Field(default="github", description="GitHub source type.")


class PaperResult(EvidenceItem):
    """Research paper evidence item."""

    source_type: Literal["papers"] = Field(default="papers", description="Research paper source type.")


class PatentResult(EvidenceItem):
    """Patent evidence item."""

    source_type: Literal["patents"] = Field(default="patents", description="Patent source type.")


class EvidenceCollection(BaseModel):
    """Evidence collected for one ASTRA atomic claim."""

    claim: Claim = Field(..., description="ASTRA atomic claim.")
    query: str = Field(..., description="Optimized semantic query used for discovery.")
    evidence: list[EvidenceItem] = Field(default_factory=list, description="Similarity-ranked evidence items.")
    metadata: list[SearchMetadata] = Field(default_factory=list, description="Per-source query metadata.")
    source_errors: list[SearchMetadata] = Field(default_factory=list, description="Sources that failed or were skipped.")


class DiscoveryOutput(BaseModel):
    """Final strict JSON response produced by Discovery Agent."""

    agent: Literal["DISCOVERY"] = Field(default="DISCOVERY", description="Agent name.")
    version: str = Field(default="0.1.0", description="Discovery schema and implementation version.")
    request_id: str = Field(..., description="Unique request identifier for tracing.")
    astra_request_id: str = Field(..., description="Request ID from the ASTRA output.")
    collections: list[EvidenceCollection] = Field(default_factory=list, description="Evidence grouped by claim.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal warnings.")


class DiscoveryRequest(BaseModel):
    """Discovery Agent input. It accepts only ASTRA structured output."""

    model_config = ConfigDict(extra="forbid")

    astra_output: AstraOutput = Field(..., description="Complete structured output from ASTRA.")


class RawSearchResult(BaseModel):
    """Normalized source result before embedding and similarity ranking."""

    source_type: SourceType = Field(..., description="Source type.")
    title: str = Field(..., description="Result title.")
    description: str = Field(default="", description="Result description.")
    url: str = Field(..., description="Result URL.")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Source metadata.")

