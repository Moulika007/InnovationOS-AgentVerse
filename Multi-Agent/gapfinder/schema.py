"""Pydantic schemas for GapFinder Agent."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from agents.astra.schema import AgentOutput as AstraOutput
from agents.discovery.schema import DiscoveryOutput


SimilarityBand = Literal["High Similarity", "Medium Similarity", "Low Similarity", "No Similarity"]
CoverageStatus = Literal["Already solved", "Partially solved", "Poorly implemented", "Missing entirely"]
GapType = Literal["feature", "technology", "research", "market", "business"]
PriorityLevel = Literal["High", "Medium", "Low"]


class GapFinderRequest(BaseModel):
    """GapFinder input containing only ASTRA memory and Discovery evidence."""

    model_config = ConfigDict(extra="forbid")

    astra_output: AstraOutput = Field(..., description="Complete ASTRA output with metadata, claims, users, technologies, and memory.")
    discovery_output: DiscoveryOutput = Field(..., description="Complete Discovery output with claim evidence and similarity data.")


class Coverage(BaseModel):
    """Coverage determination for one ASTRA claim."""

    claim_id: str = Field(..., description="ASTRA claim identifier.")
    status: CoverageStatus = Field(..., description="Whether the claim is solved, partially solved, weakly solved, or absent.")
    similarity_band: SimilarityBand = Field(..., description="Similarity class derived from Discovery evidence.")
    top_similarity_score: float = Field(..., ge=0.0, le=1.0, description="Highest Discovery similarity score for the claim.")
    average_similarity_score: float = Field(..., ge=0.0, le=1.0, description="Average Discovery similarity score for the claim.")
    similar_matches: int = Field(..., ge=0, description="Evidence count with medium or high similarity.")
    total_evidence: int = Field(..., ge=0, description="Total evidence items available for the claim.")
    coverage_ratio: float = Field(..., ge=0.0, le=1.0, description="Normalized evidence coverage estimate.")
    rationale: str = Field(..., description="Evidence-bound explanation for the coverage decision.")


class Gap(BaseModel):
    """A specific opportunity gap inferred from Discovery evidence."""

    claim_id: str = Field(..., description="ASTRA claim identifier.")
    gap_type: GapType = Field(..., description="Kind of gap detected.")
    title: str = Field(..., description="Short gap title.")
    description: str = Field(..., description="What is missing or weak in existing evidence.")
    why_it_matters: str = Field(..., description="Why the gap creates an opportunity.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting the gap.")
    supporting_urls: list[str] = Field(default_factory=list, description="Discovery source URLs supporting the gap.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence derived from evidence quantity and clarity.")


class OpportunityScore(BaseModel):
    """Deterministic opportunity score and its components."""

    claim_id: str = Field(..., description="ASTRA claim identifier.")
    score: int = Field(..., ge=0, le=100, description="Opportunity score from 0 to 100.")
    technology_gap: int = Field(..., ge=0, le=100, description="Technology gap component.")
    research_gap: int = Field(..., ge=0, le=100, description="Research gap component.")
    market_gap: int = Field(..., ge=0, le=100, description="Market gap component.")
    competition_density: int = Field(..., ge=0, le=100, description="Opportunity from lower competition density.")
    coverage: int = Field(..., ge=0, le=100, description="Opportunity from limited evidence coverage.")
    business_opportunity: int = Field(..., ge=0, le=100, description="Business opportunity component.")
    explanation: str = Field(..., description="Plain-language calculation explanation.")


class Priority(BaseModel):
    """Priority ranking for an opportunity."""

    level: PriorityLevel = Field(..., description="High, Medium, or Low ranking.")
    impact: int = Field(..., ge=0, le=100, description="Potential impact estimate.")
    ease_of_implementation: int = Field(..., ge=0, le=100, description="Ease estimate based on complexity implied by evidence.")
    business_value: int = Field(..., ge=0, le=100, description="Business value estimate.")
    rationale: str = Field(..., description="Why this priority was assigned.")


class Opportunity(BaseModel):
    """A ranked opportunity statement derived from one claim."""

    claim_id: str = Field(..., description="ASTRA claim identifier.")
    statement: str = Field(..., description="Opportunity statement explaining what is unsolved and why.")
    why: str = Field(..., description="Evidence-bound reason the opportunity exists.")
    gaps: list[Gap] = Field(default_factory=list, description="Gaps that support this opportunity.")
    score: OpportunityScore = Field(..., description="Opportunity score and components.")
    priority: Priority = Field(..., description="Priority ranking.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in this opportunity.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting this opportunity.")
    supporting_urls: list[str] = Field(default_factory=list, description="Discovery source URLs supporting this opportunity.")


class GapAnalysis(BaseModel):
    """Complete GapFinder analysis for one claim."""

    claim_id: str = Field(..., description="ASTRA claim identifier.")
    claim_text: str = Field(..., description="Original ASTRA claim text.")
    coverage: Coverage = Field(..., description="Coverage analysis for this claim.")
    feature_gaps: list[Gap] = Field(default_factory=list, description="Feature gaps.")
    technology_gaps: list[Gap] = Field(default_factory=list, description="Technology gaps.")
    research_gaps: list[Gap] = Field(default_factory=list, description="Research gaps.")
    market_gaps: list[Gap] = Field(default_factory=list, description="Market gaps.")
    business_gaps: list[Gap] = Field(default_factory=list, description="Business model gaps.")
    opportunity: Opportunity = Field(..., description="Primary opportunity for this claim.")


class GapFinderExecutionLog(BaseModel):
    """Operational log for a GapFinder run."""

    execution_time_ms: float = Field(..., ge=0.0, description="Total processing time in milliseconds.")
    claims_processed: int = Field(..., ge=0, description="Number of claims processed.")
    opportunities_found: int = Field(..., ge=0, description="Number of opportunities generated.")
    coverage: dict[str, int] = Field(default_factory=dict, description="Coverage status counts.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal warnings.")
    errors: list[str] = Field(default_factory=list, description="Fatal or validation errors captured by callers.")


class GapFinderOutput(BaseModel):
    """Final strict JSON response produced by GapFinder Agent."""

    agent: Literal["GAPFINDER"] = Field(default="GAPFINDER", description="Agent name.")
    version: str = Field(default="0.1.0", description="GapFinder schema and implementation version.")
    request_id: str = Field(..., description="Unique request identifier for tracing.")
    astra_request_id: str = Field(..., description="ASTRA request ID analyzed.")
    discovery_request_id: str = Field(..., description="Discovery request ID analyzed.")
    claim_analysis: list[GapAnalysis] = Field(default_factory=list, description="Per-claim opportunity analysis.")
    coverage_analysis: list[Coverage] = Field(default_factory=list, description="All coverage decisions.")
    feature_gaps: list[Gap] = Field(default_factory=list, description="All feature gaps.")
    technology_gaps: list[Gap] = Field(default_factory=list, description="All technology gaps.")
    research_gaps: list[Gap] = Field(default_factory=list, description="All research gaps.")
    market_gaps: list[Gap] = Field(default_factory=list, description="All market gaps.")
    business_gaps: list[Gap] = Field(default_factory=list, description="All business gaps.")
    opportunity_statements: list[str] = Field(default_factory=list, description="Ranked opportunity statements.")
    opportunities: list[Opportunity] = Field(default_factory=list, description="Ranked opportunities.")
    opportunity_scores: list[OpportunityScore] = Field(default_factory=list, description="Opportunity scores.")
    priorities: list[Priority] = Field(default_factory=list, description="Priority rankings.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Overall evidence-bound confidence.")
    shared_memory: dict[str, Any] = Field(default_factory=dict, description="ASTRA memory with appended gapfinder section.")
    execution_log: GapFinderExecutionLog = Field(..., description="Run metrics, coverage counts, warnings, and errors.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal warnings.")
