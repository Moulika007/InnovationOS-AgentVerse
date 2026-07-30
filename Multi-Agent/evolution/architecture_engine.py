"""Architecture evolution recommendations."""

from agents.astra.schema import AgentOutput as AstraOutput
from agents.evolution.schema import ArchitectureRecommendation, ImplementationPriority
from agents.gapfinder.schema import GapFinderOutput


def generate_architecture_recommendations(
    astra_output: AstraOutput,
    gapfinder_output: GapFinderOutput,
) -> list[ArchitectureRecommendation]:
    """Generate current-to-recommended architecture changes."""

    domain = astra_output.shared_memory.metadata.domain
    claims = astra_output.shared_memory.claims
    top = gapfinder_output.opportunities[0]
    top_gap = top.gaps[0].title if top.gaps else top.statement
    current = f"{domain} product with {len(claims)} ASTRA claims, {sum(len(c.evidence) for c in getattr(gapfinder_output, 'collections', []) or [])} evidence items, and {len(gapfinder_output.opportunities)} GapFinder opportunities."
    recommended = (
        f"Evidence-led product architecture with modules for {len(claims)} claims, "
        f"{len(gapfinder_output.opportunities)} opportunity registries, evolution roadmap, "
        f"recommendation traceability, and downstream critique for '{top_gap}'."
    )
    return [
        ArchitectureRecommendation(
            current_architecture=current,
            recommended_architecture=recommended,
            benefits=[
                f"Keeps every evolved decision tied to {len(top.supporting_evidence_ids)} Discovery evidence items",
                f"Separates product reasoning from source collection across {len(claims)} claims",
                "Creates clean handoff to Critic and Strategy agents",
            ],
            tradeoffs=[
                "Adds schema discipline",
                f"Requires maintaining cross-agent IDs across {len(gapfinder_output.opportunities)} opportunities",
            ],
            complexity="Medium",
            priority=ImplementationPriority(level="Build Now", rationale=f"Architecture traceability is required before later agents critique or strategize {len(claims)} claims."),
            supporting_evidence_ids=top.supporting_evidence_ids,
        )
    ]
