"""Pydantic schemas for Agent 8, ReportForge."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from agents.astra.schema import AgentOutput as AstraOutput
from agents.consensus.schema import ConsensusOutput
from agents.critic.schema import CriticOutput
from agents.discovery.schema import DiscoveryOutput
from agents.evolution.schema import EvolutionOutput
from agents.gapfinder.schema import GapFinderOutput
from agents.strategy.schema import StrategyOutput


ExecutiveDecision = Literal["Go", "Go with Improvements", "Prototype First", "Research First"]


class ReportForgeRequest(BaseModel):
    """ReportForge input containing only outputs from Agents 1-7."""

    model_config = ConfigDict(extra="forbid")

    astra_output: AstraOutput
    discovery_output: DiscoveryOutput
    gapfinder_output: GapFinderOutput
    evolution_output: EvolutionOutput
    critic_output: CriticOutput
    strategy_output: StrategyOutput
    consensus_output: ConsensusOutput


class AgentContribution(BaseModel):
    """One agent contribution row."""

    agent: str
    responsibility: str
    key_contribution: str
    output_generated: str


class ComparisonItem(BaseModel):
    """Before and after comparison with rationale."""

    category: str
    before: str
    after: str
    why_changed: str


class ChangeLogItem(BaseModel):
    """Innovation change-log row."""

    before: str
    after: str
    changed_by: str
    reason: str
    expected_impact: str


class RiskSummary(BaseModel):
    """Risk summary by category."""

    category: Literal["Technical", "Business", "Security", "Privacy", "Implementation"]
    risks: list[str] = Field(default_factory=list)
    mitigations: list[str] = Field(default_factory=list)


class InnovationScore(BaseModel):
    """Scorecard item."""

    category: Literal["Innovation", "Technical Readiness", "Business Readiness", "Market Readiness", "Execution Readiness"]
    score: int = Field(..., ge=0, le=100)
    explanation: str


class ReportDocuments(BaseModel):
    """ReportForge multi-format generated documents."""

    model_config = ConfigDict(populate_by_name=True)

    markdown: str
    html: str
    json_payload: dict[str, Any] = Field(..., alias="json")
    mermaid: str
    pdf_outline: list[str] = Field(default_factory=list)
    ppt_outline: list[str] = Field(default_factory=list)


class ReportForgeExecutionLog(BaseModel):
    """Operational log for ReportForge."""

    execution_time_ms: float = Field(..., ge=0.0)
    sections_generated: int = Field(..., ge=0)
    change_log_items: int = Field(..., ge=0)
    persisted: bool
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class ReportForgeOutput(BaseModel):
    """Final strict JSON response produced by ReportForge."""

    agent: Literal["REPORTFORGE"] = "REPORTFORGE"
    version: str = "0.1.0"
    request_id: str
    astra_request_id: str
    discovery_request_id: str
    gapfinder_request_id: str
    evolution_request_id: str
    critic_request_id: str
    strategy_request_id: str
    consensus_request_id: str
    executive_summary: dict[str, str]
    original_project_snapshot: dict[str, Any]
    agent_contribution_matrix: list[AgentContribution]
    before_after_comparison: list[ComparisonItem]
    innovation_change_log: list[ChangeLogItem]
    evidence_summary: list[str]
    gap_analysis_summary: list[str]
    evolution_timeline: list[str]
    risk_summary: list[RiskSummary]
    strategy_summary: dict[str, Any]
    innovation_audit: dict[str, list[str]]
    innovation_scorecard: list[InnovationScore]
    executive_recommendation: ExecutiveDecision
    recommendation_reason: str
    documents: ReportDocuments
    shared_memory: dict[str, Any] = Field(default_factory=dict)
    confidence: float = Field(..., ge=0.0, le=1.0)
    execution_log: ReportForgeExecutionLog
    warnings: list[str] = Field(default_factory=list)
