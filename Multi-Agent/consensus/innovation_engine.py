"""Innovation advisor engine."""

from agents.consensus.schema import (
    CompetitiveDifferentiation,
    ConsensusRequest,
    FinalOptimizedProject,
    ImprovementMetric,
    InnovationImprovementReport,
    InnovationOpportunity,
    OptimizedProblemStatement,
)


def optimize_problem_statement(request: ConsensusRequest) -> OptimizedProblemStatement:
    """Rewrite the problem statement for multiple audiences."""

    original = request.astra_output.shared_memory.metadata.problem
    domain = request.astra_output.shared_memory.metadata.domain
    return OptimizedProblemStatement(
        original=original,
        professional=f"{domain} teams need a reliable way to convert fragmented evidence, product gaps, risks, and implementation constraints into an actionable execution strategy.",
        research_oriented=f"The project addresses how evidence-backed multi-agent reasoning can identify gaps, resolve strategy conflicts, and improve execution planning for {domain} workflows.",
        investor_friendly=f"{domain} organizations lose time and budget when innovation decisions are disconnected from evidence, risk, and execution planning; this platform turns that process into a repeatable decision engine.",
        hackathon_friendly=f"Build an AI executive board that turns {domain} ideas into evidence-backed gaps, risks, strategy, consensus, and an optimized product roadmap.",
        supporting_references=["ASTRA.shared_memory.metadata.problem", "Discovery.collections", "GapFinder.opportunities", "Strategy.roadmap"],
    )


def generate_innovation_opportunities(request: ConsensusRequest) -> list[InnovationOpportunity]:
    """Generate high-impact innovation opportunities from detected gaps."""

    opportunities: list[InnovationOpportunity] = []
    for opportunity in request.gapfinder_output.opportunities[:5]:
        opportunities.append(
            InnovationOpportunity(
                title=f"Executive gap resolution for {opportunity.claim_id}",
                detected_gap=opportunity.statement,
                feature=f"Guided workflow that turns {opportunity.claim_id} into a tracked improvement decision.",
                innovation_value="Creates a direct bridge from gap detection to executive action.",
                business_value=opportunity.priority.rationale,
                technical_value="Uses existing agent outputs and shared memory instead of new external evidence.",
                difficulty="Medium",
                priority=opportunity.priority.level,
                supporting_references=[f"GapFinder.opportunities:{opportunity.claim_id}"],
            )
        )
    return opportunities


def competitive_differentiation(request: ConsensusRequest) -> CompetitiveDifferentiation:
    """Generate competitive differentiation."""

    return CompetitiveDifferentiation(
        competitor_difference=[
            "Differentiates through full chain reasoning from understanding to discovery, gaps, evolution, critique, strategy, and consensus.",
            "Uses explicit conflict resolution instead of a single-pass recommendation.",
            "Keeps innovation advice tied to prior evidence and shared memory.",
        ],
        defensibility=[
            "Cross-agent traceability is harder to copy than isolated feature generation.",
            "Risk-aware consensus creates governance value for serious teams.",
            "Optimized roadmap links technical execution and business strategy.",
        ],
        unique_value_proposition="An evidence-backed executive innovation board that turns project ideas into safer, stronger, and more investable execution plans.",
        supporting_references=["Discovery.collections", "GapFinder.opportunities", "Critic.mitigation_strategies", "Strategy.roadmap"],
    )


def improvement_report(request: ConsensusRequest, opportunities: list[InnovationOpportunity]) -> InnovationImprovementReport:
    """Generate innovation improvement report."""

    return InnovationImprovementReport(
        current_strengths=["Structured previous-agent pipeline", "Evidence-backed gaps", "Risk-aware strategy", "Shared-memory traceability"],
        current_weaknesses=["Production readiness depends on Critic mitigations", "Business model requires market validation", "Advanced features must be phased"],
        biggest_innovation_opportunities=[item.title for item in opportunities],
        missing_features=[gap.title for gap in request.gapfinder_output.feature_gaps[:5]],
        suggested_technologies=[item.recommendation for item in request.strategy_output.technology_stack[:5]],
        suggested_business_changes=["Start with focused pilots", "Package premium evidence-to-execution workflows", "Add domain expert validation"],
        expected_innovation_gain="High if prioritized gap-solving features are implemented after risk gates.",
    )


def generate_improvement_metrics(request: ConsensusRequest, opportunities: list[InnovationOpportunity]) -> list[ImprovementMetric]:
    """Estimate improvement metrics."""

    gap_score = min(100, 55 + len(request.gapfinder_output.opportunities) * 5)
    tech_score = min(100, 55 + len(request.strategy_output.technology_stack) * 2)
    risk_penalty = min(25, len(request.critic_output.mitigation_strategies) * 2)
    opp_count = len(opportunities)
    gap_count = len(request.gapfinder_output.opportunities)
    tech_count = len(request.strategy_output.technology_stack)
    mit_count = len(request.critic_output.mitigation_strategies)
    user_count = len(request.astra_output.shared_memory.users)
    market_gap_count = len(request.gapfinder_output.market_gaps)
    return [
        ImprovementMetric(category="Innovation Improvement", score=min(100, gap_score + opp_count * 3), calculation=f"Computed from {gap_count} detected gaps and {opp_count} innovation opportunities.", supporting_references=["GapFinder.opportunities", "Consensus.innovation_opportunities"]),
        ImprovementMetric(category="Business Improvement", score=max(45, 75 - risk_penalty), calculation=f"Adjusted by {mit_count} unresolved mitigation strategies (penalty {risk_penalty}).", supporting_references=["Critic.mitigation_strategies", "Consensus.optimized_business_model"]),
        ImprovementMetric(category="Technical Improvement", score=tech_score, calculation=f"Computed from {tech_count} technology stack decisions in Strategy.", supporting_references=["Strategy.technology_stack"]),
        ImprovementMetric(category="Scalability Improvement", score=min(100, 60 + len(request.strategy_output.scalability_plan.model_dump()) * 3), calculation=f"Computed from Strategy scalability plan with {len(request.strategy_output.scalability_plan.model_dump())} configured dimensions.", supporting_references=["Strategy.scalability_plan"]),
        ImprovementMetric(category="Market Improvement", score=min(100, 58 + user_count * 5 + market_gap_count * 4), calculation=f"Computed from {user_count} target users and {market_gap_count} market gap signals.", supporting_references=["ASTRA.shared_memory.users", "GapFinder.market_gaps"]),
    ]


def final_optimized_project(request: ConsensusRequest, title: str, problem: str, features: list[str], technologies: list[str], roadmap: list[str]) -> FinalOptimizedProject:
    """Generate final optimized project package."""

    users = [user.name for user in request.astra_output.shared_memory.users]
    keywords = [keyword.term for keyword in request.astra_output.shared_memory.keywords]
    return FinalOptimizedProject(
        optimized_title=title,
        optimized_problem_statement=problem,
        optimized_features=features,
        optimized_architecture=request.strategy_output.architecture.high_level_architecture,
        optimized_technologies=technologies,
        optimized_keywords=keywords,
        optimized_target_users=users,
        optimized_business_model=["Focused pilots", "Premium execution-planning workflow", "Domain expert validation"],
        optimized_roadmap=roadmap,
    )
