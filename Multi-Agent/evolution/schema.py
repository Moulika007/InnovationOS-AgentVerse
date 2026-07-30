"""Pydantic schemas for Evolution Agent."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from agents.astra.schema import AgentOutput as AstraOutput
from agents.discovery.schema import DiscoveryOutput
from agents.gapfinder.schema import GapFinderOutput


VersionStage = Literal["Version 1", "Version 2", "Version 3", "Version 4"]
FeatureAction = Literal["Keep", "Modify", "Merge", "Remove", "Replace", "Add"]
ImplementationPriorityLevel = Literal["Build Now", "Build Later", "Future Research", "Nice to Have"]
DifficultyLevel = Literal["Low", "Medium", "High"]


class EvolutionRequest(BaseModel):
    """Evolution input containing only outputs from previous agents."""

    model_config = ConfigDict(extra="forbid")

    astra_output: AstraOutput = Field(..., description="ASTRA output with project memory, claims, users, and technologies.")
    discovery_output: DiscoveryOutput = Field(..., description="Discovery output with evidence already collected.")
    gapfinder_output: GapFinderOutput = Field(..., description="GapFinder output with opportunities and priorities.")


class ImplementationPriority(BaseModel):
    """Implementation priority for a recommendation."""

    level: ImplementationPriorityLevel = Field(..., description="When the recommendation should be implemented.")
    rationale: str = Field(..., description="Evidence-backed reason for the priority.")


class EvolutionVersion(BaseModel):
    """One stage in the product evolution roadmap."""

    version: VersionStage = Field(..., description="Evolution roadmap stage.")
    name: str = Field(..., description="Short version name.")
    description: str = Field(..., description="Product state at this version.")
    what_changed: list[str] = Field(default_factory=list, description="Changes introduced in this version.")
    why_changed: list[str] = Field(default_factory=list, description="Evidence or gap-backed reasons for changes.")
    gaps_solved: list[str] = Field(default_factory=list, description="Gap titles or opportunity statements addressed.")
    expected_impact: str = Field(..., description="Expected product, user, technical, or business impact.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting this version.")
    priority: ImplementationPriority = Field(..., description="Implementation priority for this version.")


class FeatureRecommendation(BaseModel):
    """Feature-level evolution recommendation."""

    feature: str = Field(..., description="Current or proposed feature.")
    action: FeatureAction = Field(..., description="Keep, Modify, Merge, Remove, Replace, or Add.")
    recommendation: str = Field(..., description="Recommended feature evolution.")
    why: str = Field(..., description="Evidence-backed reason for the action.")
    gap_solved: str = Field(..., description="GapFinder gap or opportunity addressed.")
    business_value: str = Field(..., description="Business value created by this feature decision.")
    technical_value: str = Field(..., description="Technical value created by this feature decision.")
    innovation_value: str = Field(..., description="Differentiation or innovation value.")
    implementation_difficulty: DifficultyLevel = Field(..., description="Implementation difficulty.")
    priority: ImplementationPriority = Field(..., description="Implementation priority.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting this recommendation.")


class TechnologyRecommendation(BaseModel):
    """Technology evolution recommendation."""

    area: str = Field(..., description="Technology area such as AI models, databases, architecture, APIs, deployment, UX, or scalability.")
    current_state: str = Field(..., description="Current technology state inferred from ASTRA and evidence.")
    recommendation: str = Field(..., description="Recommended technology change.")
    why: str = Field(..., description="Evidence-backed reason for the technology change.")
    benefits: list[str] = Field(default_factory=list, description="Expected benefits.")
    tradeoffs: list[str] = Field(default_factory=list, description="Expected trade-offs.")
    priority: ImplementationPriority = Field(..., description="Implementation priority.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting this recommendation.")


class ArchitectureRecommendation(BaseModel):
    """Architecture evolution recommendation."""

    current_architecture: str = Field(..., description="Current architecture inferred from previous outputs.")
    recommended_architecture: str = Field(..., description="Recommended architecture.")
    benefits: list[str] = Field(default_factory=list, description="Benefits of the recommendation.")
    tradeoffs: list[str] = Field(default_factory=list, description="Trade-offs of the recommendation.")
    complexity: DifficultyLevel = Field(..., description="Implementation complexity.")
    priority: ImplementationPriority = Field(..., description="Implementation priority.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting this recommendation.")


class WorkflowRecommendation(BaseModel):
    """Workflow and orchestration evolution recommendation."""

    current_workflow: str = Field(..., description="Current workflow inferred from previous agents.")
    recommended_workflow: str = Field(..., description="Recommended workflow or orchestration improvement.")
    automation_value: str = Field(..., description="Automation value created by the workflow change.")
    agent_communication_value: str = Field(..., description="How agent communication improves.")
    priority: ImplementationPriority = Field(..., description="Implementation priority.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting this recommendation.")


class InnovationOpportunity(BaseModel):
    """Advanced innovation opportunity derived from GapFinder findings."""

    title: str = Field(..., description="Opportunity title.")
    description: str = Field(..., description="Evidence-backed opportunity description.")
    opportunity_type: Literal["Unique Feature", "Advanced Feature", "Future Feature", "Research Feature", "Patent Opportunity"] = Field(
        ..., description="Opportunity category."
    )
    business_value: str = Field(..., description="Business value of the opportunity.")
    technical_value: str = Field(..., description="Technical value of the opportunity.")
    innovation_value: str = Field(..., description="Innovation or defensibility value.")
    implementation_difficulty: DifficultyLevel = Field(..., description="Implementation difficulty.")
    priority: ImplementationPriority = Field(..., description="Implementation priority.")
    supporting_gap_ids: list[str] = Field(default_factory=list, description="GapFinder claim IDs supporting this opportunity.")
    supporting_evidence_ids: list[str] = Field(default_factory=list, description="Discovery embedding IDs supporting this opportunity.")


class EvolutionScore(BaseModel):
    """Deterministic evolution score and components."""

    score: int = Field(..., ge=0, le=100, description="Evolution score from 0 to 100.")
    innovation_improvement: int = Field(..., ge=0, le=100, description="Innovation improvement component.")
    technical_improvement: int = Field(..., ge=0, le=100, description="Technical improvement component.")
    business_improvement: int = Field(..., ge=0, le=100, description="Business improvement component.")
    scalability_improvement: int = Field(..., ge=0, le=100, description="Scalability improvement component.")
    user_value: int = Field(..., ge=0, le=100, description="User value component.")
    explanation: str = Field(..., description="Score calculation explanation.")


class EvolutionExecutionLog(BaseModel):
    """Operational log for an Evolution run."""

    execution_time_ms: float = Field(..., ge=0.0, description="Total processing time in milliseconds.")
    versions_generated: int = Field(..., ge=0, description="Number of versions generated.")
    recommendations: int = Field(..., ge=0, description="Total recommendations generated.")
    architecture_changes: int = Field(..., ge=0, description="Architecture recommendations generated.")
    feature_changes: int = Field(..., ge=0, description="Feature recommendations generated.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal warnings.")
    errors: list[str] = Field(default_factory=list, description="Fatal or validation errors captured by callers.")


class EvolutionOutput(BaseModel):
    """Final strict JSON response produced by Evolution Agent."""

    agent: Literal["EVOLUTION"] = Field(default="EVOLUTION", description="Agent name.")
    version: str = Field(default="0.1.0", description="Evolution schema and implementation version.")
    request_id: str = Field(..., description="Unique request identifier for tracing.")
    astra_request_id: str = Field(..., description="ASTRA request ID analyzed.")
    discovery_request_id: str = Field(..., description="Discovery request ID analyzed.")
    gapfinder_request_id: str = Field(..., description="GapFinder request ID analyzed.")
    evolution_versions: list[EvolutionVersion] = Field(default_factory=list, description="Version 1-4 evolution roadmap.")
    feature_changes: list[FeatureRecommendation] = Field(default_factory=list, description="Feature evolution recommendations.")
    technology_changes: list[TechnologyRecommendation] = Field(default_factory=list, description="Technology recommendations.")
    architecture_changes: list[ArchitectureRecommendation] = Field(default_factory=list, description="Architecture recommendations.")
    workflow_changes: list[WorkflowRecommendation] = Field(default_factory=list, description="Workflow recommendations.")
    innovation_opportunities: list[InnovationOpportunity] = Field(default_factory=list, description="Evidence-backed innovation opportunities.")
    implementation_priority: list[ImplementationPriority] = Field(default_factory=list, description="All implementation priorities.")
    evolution_score: EvolutionScore = Field(..., description="Evolution score and calculation.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence.")
    shared_memory: dict[str, Any] = Field(default_factory=dict, description="Shared memory with appended evolution section.")
    execution_log: EvolutionExecutionLog = Field(..., description="Run metrics, warnings, and errors.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal warnings.")
