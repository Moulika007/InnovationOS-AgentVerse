"""Pydantic schemas for Strategy Agent."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from agents.astra.schema import AgentOutput as AstraOutput
from agents.critic.schema import CriticOutput
from agents.discovery.schema import DiscoveryOutput
from agents.evolution.schema import EvolutionOutput
from agents.gapfinder.schema import GapFinderOutput


CostLevel = Literal["Low", "Medium", "High"]
DifficultyLevel = Literal["Low", "Medium", "High"]
PriorityLevel = Literal["Critical", "High", "Medium", "Low"]


class StrategyRequest(BaseModel):
    """Strategy input containing only previous-agent outputs."""

    model_config = ConfigDict(extra="forbid")

    astra_output: AstraOutput = Field(..., description="ASTRA output with project understanding and shared memory.")
    discovery_output: DiscoveryOutput = Field(..., description="Discovery output with already collected evidence.")
    gapfinder_output: GapFinderOutput = Field(..., description="GapFinder output with opportunity analysis.")
    evolution_output: EvolutionOutput = Field(..., description="Evolution output with feature, architecture, and workflow improvements.")
    critic_output: CriticOutput = Field(..., description="Critic output with risks, mitigations, readiness, and cost review.")


class ArchitectureComponent(BaseModel):
    """One architecture component and its evidence-bound purpose."""

    name: str = Field(..., description="Component name.")
    responsibility: str = Field(..., description="What this component owns.")
    why_it_exists: str = Field(..., description="Why the component is needed based on prior outputs.")
    dependencies: list[str] = Field(default_factory=list, description="Components, services, or data it depends on.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the component.")


class ArchitecturePlan(BaseModel):
    """Full solution architecture plan."""

    high_level_architecture: str = Field(..., description="High-level architecture narrative.")
    component_architecture: list[ArchitectureComponent] = Field(default_factory=list, description="Major product and platform components.")
    service_architecture: list[str] = Field(default_factory=list, description="Services or modules to implement.")
    data_flow: list[str] = Field(default_factory=list, description="Ordered data flow through the system.")
    module_dependencies: list[str] = Field(default_factory=list, description="Important module dependency relationships.")
    external_services: list[str] = Field(default_factory=list, description="External services already implied by previous outputs.")
    database_architecture: list[str] = Field(default_factory=list, description="Database entities and persistence responsibilities.")
    agent_communication: list[str] = Field(default_factory=list, description="How agents exchange state and outputs.")
    risk_adjustments: list[str] = Field(default_factory=list, description="Architecture changes made because of Critic risks.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting this architecture.")


class TechnologyRecommendation(BaseModel):
    """Technology recommendation with alternatives and trade-offs."""

    area: Literal[
        "Frontend",
        "Backend",
        "Database",
        "Authentication",
        "Vector Database",
        "Caching",
        "LLM",
        "Embedding Model",
        "Cloud",
        "Deployment",
        "Monitoring",
        "CI/CD",
        "Testing Framework",
        "Containerization",
    ] = Field(..., description="Technology decision area.")
    recommendation: str = Field(..., description="Recommended technology or technology class.")
    why_selected: str = Field(..., description="Why this choice fits prior-agent outputs.")
    alternatives: list[str] = Field(default_factory=list, description="Alternative technologies from prior outputs or conservative platform equivalents.")
    tradeoffs: list[str] = Field(default_factory=list, description="Trade-offs of the recommendation.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting this decision.")


class RoadmapPhase(BaseModel):
    """Implementation roadmap phase."""

    phase: Literal["Phase 1", "Phase 2", "Phase 3", "Phase 4"] = Field(..., description="Roadmap phase.")
    objectives: list[str] = Field(default_factory=list, description="Primary objectives for the phase.")
    deliverables: list[str] = Field(default_factory=list, description="Concrete outputs to ship.")
    dependencies: list[str] = Field(default_factory=list, description="Dependencies that must be satisfied.")
    estimated_duration: str = Field(..., description="Estimated duration expressed as a planning range.")
    difficulty: DifficultyLevel = Field(..., description="Relative implementation difficulty.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting this phase.")


class DevelopmentTask(BaseModel):
    """Actionable development task."""

    id: str = Field(..., description="Stable task identifier.")
    area: Literal["Frontend", "Backend", "Database", "AI", "Deployment", "Authentication", "Testing", "Documentation", "Security", "Product"] = Field(
        ..., description="Task area."
    )
    title: str = Field(..., description="Task title.")
    description: str = Field(..., description="Implementation work to complete.")
    priority: PriorityLevel = Field(..., description="Task priority.")
    dependencies: list[str] = Field(default_factory=list, description="Task IDs or deliverables required first.")
    risk_ids: list[str] = Field(default_factory=list, description="Critic risk IDs mitigated by this task.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the task.")


class InfrastructurePlan(BaseModel):
    """Infrastructure and operations plan."""

    development_environment: list[str] = Field(default_factory=list, description="Local development requirements.")
    production_environment: list[str] = Field(default_factory=list, description="Production runtime requirements.")
    cloud_provider: str = Field(..., description="Cloud provider recommendation or evidence-bound hosting class.")
    docker: str = Field(..., description="Docker usage plan.")
    kubernetes: str = Field(..., description="Kubernetes usage decision.")
    storage: list[str] = Field(default_factory=list, description="Storage needs.")
    secrets_management: str = Field(..., description="Secrets management plan.")
    logging: str = Field(..., description="Logging plan.")
    monitoring: str = Field(..., description="Monitoring plan.")
    backups: str = Field(..., description="Backup plan.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the plan.")


class DeploymentPlan(BaseModel):
    """Deployment plan for local, staging, and production."""

    local_development: list[str] = Field(default_factory=list, description="Local development workflow.")
    staging: list[str] = Field(default_factory=list, description="Staging deployment workflow.")
    production: list[str] = Field(default_factory=list, description="Production deployment workflow.")
    ci_cd_pipeline: list[str] = Field(default_factory=list, description="CI/CD pipeline stages.")
    rollback_strategy: list[str] = Field(default_factory=list, description="Rollback and recovery steps.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the plan.")


class ScalabilityPlan(BaseModel):
    """Scalability strategy."""

    caching: list[str] = Field(default_factory=list, description="Caching strategy.")
    horizontal_scaling: list[str] = Field(default_factory=list, description="Horizontal scaling strategy.")
    database_scaling: list[str] = Field(default_factory=list, description="Database scaling strategy.")
    load_balancing: list[str] = Field(default_factory=list, description="Load balancing strategy.")
    background_workers: list[str] = Field(default_factory=list, description="Background worker strategy.")
    queues: list[str] = Field(default_factory=list, description="Queueing strategy.")
    streaming: list[str] = Field(default_factory=list, description="Streaming strategy.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the plan.")


class CostEstimate(BaseModel):
    """Cost estimate by area."""

    area: Literal["Infrastructure", "API", "Cloud", "Storage", "Development", "Maintenance"] = Field(..., description="Cost area.")
    level: CostLevel = Field(..., description="Low, Medium, or High cost level.")
    rationale: str = Field(..., description="Why the cost level is expected.")
    cost_drivers: list[str] = Field(default_factory=list, description="Primary cost drivers.")
    controls: list[str] = Field(default_factory=list, description="Cost-control actions.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the estimate.")


class TeamRole(BaseModel):
    """One recommended team role."""

    role: str = Field(..., description="Role title.")
    responsibilities: list[str] = Field(default_factory=list, description="Role responsibilities.")
    allocation: str = Field(..., description="Suggested allocation or staffing level.")


class TeamPlan(BaseModel):
    """Minimum team plan."""

    minimum_team_size: int = Field(..., ge=1, description="Minimum number of people needed.")
    roles: list[TeamRole] = Field(default_factory=list, description="Roles and responsibilities.")
    timeline: str = Field(..., description="Expected implementation timeline.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the plan.")


class SuccessMetric(BaseModel):
    """Strategy success metric."""

    category: Literal["Technical KPI", "Business KPI", "Performance Metric", "Scalability Metric", "Adoption Metric"] = Field(
        ..., description="Metric category."
    )
    name: str = Field(..., description="Metric name.")
    target: str = Field(..., description="Target threshold or tracking goal.")
    why_it_matters: str = Field(..., description="Why the metric matters to this project.")
    supporting_references: list[str] = Field(default_factory=list, description="Previous-agent references supporting the metric.")


class StrategyExecutionLog(BaseModel):
    """Operational log for a Strategy run."""

    execution_time_ms: float = Field(..., ge=0.0, description="Total processing time in milliseconds.")
    architecture_generated: bool = Field(..., description="Whether architecture was generated.")
    roadmap_generated: bool = Field(..., description="Whether roadmap was generated.")
    tasks_generated: int = Field(..., ge=0, description="Number of development tasks generated.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal warnings.")
    errors: list[str] = Field(default_factory=list, description="Fatal errors captured by callers.")


class StrategyOutput(BaseModel):
    """Final strict JSON response produced by Strategy Agent."""

    agent: Literal["STRATEGY"] = Field(default="STRATEGY", description="Agent name.")
    version: str = Field(default="0.1.0", description="Strategy schema and implementation version.")
    request_id: str = Field(..., description="Unique request identifier for tracing.")
    astra_request_id: str = Field(..., description="ASTRA request ID planned from.")
    discovery_request_id: str = Field(..., description="Discovery request ID planned from.")
    gapfinder_request_id: str = Field(..., description="GapFinder request ID planned from.")
    evolution_request_id: str = Field(..., description="Evolution request ID planned from.")
    critic_request_id: str = Field(..., description="Critic request ID planned from.")
    architecture: ArchitecturePlan = Field(..., description="Solution architecture plan.")
    technology_stack: list[TechnologyRecommendation] = Field(default_factory=list, description="Recommended technology stack.")
    roadmap: list[RoadmapPhase] = Field(default_factory=list, description="Four-phase implementation roadmap.")
    development_tasks: list[DevelopmentTask] = Field(default_factory=list, description="Prioritized development tasks.")
    infrastructure_plan: InfrastructurePlan = Field(..., description="Infrastructure plan.")
    deployment_plan: DeploymentPlan = Field(..., description="Deployment plan.")
    scalability_plan: ScalabilityPlan = Field(..., description="Scalability plan.")
    cost_estimate: list[CostEstimate] = Field(default_factory=list, description="Cost estimate.")
    team_plan: TeamPlan = Field(..., description="Minimum team plan.")
    kpis: list[SuccessMetric] = Field(default_factory=list, description="Success metrics and KPIs.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence in strategy.")
    shared_memory: dict[str, Any] = Field(default_factory=dict, description="Shared memory with appended strategy section.")
    execution_log: StrategyExecutionLog = Field(..., description="Run metrics, warnings, and errors.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal warnings.")
