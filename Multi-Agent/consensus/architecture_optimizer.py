"""Architecture optimization."""

from agents.consensus.schema import ArchitectureRecommendation, ConsensusRequest, TechnologyRecommendation


def optimize_architecture(request: ConsensusRequest) -> ArchitectureRecommendation:
    """Optimize architecture from Strategy and Critic."""

    current = request.strategy_output.architecture.high_level_architecture
    return ArchitectureRecommendation(
        current_architecture=current,
        recommended_architecture=(
            "Keep the Strategy layered architecture, but make evidence traceability, risk gates, and provider configuration "
            "first-class architecture rules before any production launch."
        ),
        benefits=["Preserves previous-agent traceability", "Makes Critic mitigations enforceable", "Avoids premature provider lock-in"],
        tradeoffs=["Adds implementation discipline", "May slow early feature velocity"],
        implementation_cost="Medium",
        supporting_references=["Strategy.architecture", "Critic.architecture_review", "Critic.mitigation_strategies"],
    )


def optimize_technologies(request: ConsensusRequest) -> list[TechnologyRecommendation]:
    """Optimize technology choices."""

    return [
        TechnologyRecommendation(
            area=item.area,
            recommendation=f"Adopt Strategy recommendation with an explicit validation gate: {item.recommendation}",
            why=item.why_selected,
            tradeoffs=item.tradeoffs,
            supporting_references=item.supporting_references + [f"Strategy.technology_stack:{item.area}"],
        )
        for item in request.strategy_output.technology_stack
    ]
