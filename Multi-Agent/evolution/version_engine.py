"""Evolution roadmap generation."""

from agents.astra.schema import AgentOutput as AstraOutput
from agents.evolution.schema import EvolutionVersion, ImplementationPriority
from agents.gapfinder.schema import GapFinderOutput, Opportunity


def generate_versions(
    astra_output: AstraOutput,
    gapfinder_output: GapFinderOutput,
) -> list[EvolutionVersion]:
    """Generate Version 1-4 evolution roadmap from previous-agent outputs."""

    metadata = astra_output.shared_memory.metadata
    claims = astra_output.shared_memory.claims
    top = gapfinder_output.opportunities[0]
    second = gapfinder_output.opportunities[1] if len(gapfinder_output.opportunities) > 1 else top
    gap_titles = _gap_titles(top)
    second_gap_titles = _gap_titles(second)
    evidence_ids = top.supporting_evidence_ids
    claim_texts = [c.text for c in claims[:4]]
    research_gaps = [gap.title for gap in gapfinder_output.research_gaps[:3]]
    return [
        EvolutionVersion(
            version="Version 1",
            name="Original Idea",
            description=metadata.proposed_solution,
            what_changed=claim_texts if claim_texts else ["Baseline captured from ASTRA without adding new scope."],
            why_changed=["Version 1 preserves the original idea for comparison."],
            gaps_solved=[],
            expected_impact=f"Creates a stable reference point with {len(claims)} original claims for later versions.",
            supporting_evidence_ids=evidence_ids,
            priority=ImplementationPriority(level="Build Now", rationale="The baseline is needed to judge evolution quality."),
        ),
        EvolutionVersion(
            version="Version 2",
            name="Gap-Aligned Improvement",
            description=f"Strengthen {metadata.project_title} around the highest-ranked GapFinder opportunity.",
            what_changed=[top.statement, f"Features modified to address {len(gap_titles)} gaps with {len(evidence_ids)} evidence items."],
            why_changed=[top.why],
            gaps_solved=gap_titles,
            expected_impact=f"Improves value by solving {len(gap_titles)} gaps with {top.score.coverage}% coverage gap score.",
            supporting_evidence_ids=evidence_ids,
            priority=ImplementationPriority(level=_priority(top), rationale=f"Driven by GapFinder priority {top.priority.level} (score {top.score.score})."),
        ),
        EvolutionVersion(
            version="Version 3",
            name="Differentiated Product System",
            description=f"Convert the improved idea into a traceable product system addressing {len(second_gap_titles)} secondary gaps.",
            what_changed=[
                f"Add evidence-to-feature traceability across {len(claims)} claims and {len(gapfinder_output.opportunities)} opportunities.",
                f"Solve secondary gap: {second_gap_titles[0] if second_gap_titles else 'N/A'}.",
            ],
            why_changed=[second.statement, f"Differentiation requires addressing {second.score.technology_gap}% technology gap."],
            gaps_solved=second_gap_titles,
            expected_impact=f"Creates clearer differentiation by solving both primary ({len(gap_titles)}) and secondary ({len(second_gap_titles)}) gap sets.",
            supporting_evidence_ids=second.supporting_evidence_ids,
            priority=ImplementationPriority(level=_priority(second), rationale="Differentiation depends on the next strongest opportunity."),
        ),
        EvolutionVersion(
            version="Version 4",
            name="Future Vision",
            description=f"Become a defensible innovation system with {len(research_gaps)} research tracks and patent-ready paths.",
            what_changed=[
                f"Promote {len(research_gaps)} high-uncertainty gaps into research tracks: {', '.join(research_gaps[:2]) if research_gaps else 'pending research gap analysis'}.",
                f"Capture patent opportunities where Discovery's {len(evidence_ids)} evidence items show defensible gaps.",
            ],
            why_changed=["Future evolution should make the solution harder to copy without inventing unsupported features."],
            gaps_solved=research_gaps or gap_titles,
            expected_impact=f"Builds long-term defensibility through {len(research_gaps)} research tracks and {len(evidence_ids)} traceable evidence items.",
            supporting_evidence_ids=evidence_ids,
            priority=ImplementationPriority(level="Future Research", rationale="Future vision depends on validation from Critic and Strategy agents."),
        ),
    ]


def _gap_titles(opportunity: Opportunity) -> list[str]:
    return [gap.title for gap in opportunity.gaps] or [opportunity.statement]


def _priority(opportunity: Opportunity) -> str:
    if opportunity.priority.level == "High":
        return "Build Now"
    if opportunity.priority.level == "Medium":
        return "Build Later"
    return "Nice to Have"
