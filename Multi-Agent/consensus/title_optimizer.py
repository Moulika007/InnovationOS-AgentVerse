"""Project title optimization."""

from agents.consensus.schema import ConsensusRequest, OptimizedTitle


def optimize_title(request: ConsensusRequest) -> OptimizedTitle:
    """Optimize the project title."""

    metadata = request.astra_output.shared_memory.metadata
    domain = metadata.domain
    base = metadata.project_title.strip()
    candidates = [
        f"{base} Intelligence",
        f"{domain} InnovationOS",
        f"{domain} Evidence-to-Execution Platform",
    ]
    selected = candidates[2] if domain and domain.lower() not in base.lower() else candidates[0]
    return OptimizedTitle(
        current_title=base,
        suggested_titles=candidates,
        selected_title=selected,
        why="The title connects the domain, evidence foundation, and execution value identified by prior agents.",
        expected_branding_improvement="Improves investor clarity, hackathon memorability, and enterprise positioning.",
        supporting_references=["ASTRA.shared_memory.metadata", "GapFinder.opportunities", "Strategy.architecture"],
    )

