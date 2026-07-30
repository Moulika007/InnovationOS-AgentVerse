"""Innovation roadmap optimization."""

from agents.consensus.schema import ConsensusRequest, OptimizedRoadmapStage


def optimize_roadmap(request: ConsensusRequest) -> list[OptimizedRoadmapStage]:
    """Create optimized innovation roadmap."""

    return [
        OptimizedRoadmapStage(stage="Current Project", what_changed=["Preserve the evidence-backed core concept", "Keep Strategy architecture as baseline"], why="Current project has enough previous-agent support to continue.", innovation_gained="Clarifies the core evidence-to-execution value.", supporting_references=["ASTRA.shared_memory.metadata", "Strategy.architecture"]),
        OptimizedRoadmapStage(stage="Version 2", what_changed=["Add priority gap-solving features", "Add risk mitigation gates"], why="GapFinder and Critic jointly define what must improve first.", innovation_gained="Turns gaps into safer differentiated workflows.", supporting_references=["GapFinder.opportunities", "Critic.mitigation_strategies"]),
        OptimizedRoadmapStage(stage="Version 3", what_changed=["Expand configurable AI workflows", "Add stronger observability and cost controls"], why="Strategy supports a staged technology plan.", innovation_gained="Improves technical defensibility and operating maturity.", supporting_references=["Strategy.technology_stack", "Strategy.scalability_plan"]),
        OptimizedRoadmapStage(stage="Future Vision", what_changed=["Create a repeatable innovation board experience", "Support adjacent user groups and industries"], why="Consensus transforms agent outputs into an executive decision system.", innovation_gained="Makes the product harder to copy through end-to-end multi-agent governance.", supporting_references=["Consensus.agreement_matrix", "Evolution.innovation_opportunities"]),
    ]
