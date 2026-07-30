"""Technology evolution recommendations."""

from agents.astra.schema import AgentOutput as AstraOutput
from agents.evolution.schema import ImplementationPriority, TechnologyRecommendation
from agents.gapfinder.schema import GapFinderOutput


def generate_technology_recommendations(
    astra_output: AstraOutput,
    gapfinder_output: GapFinderOutput,
) -> list[TechnologyRecommendation]:
    """Recommend better technology choices from known gaps and project technologies."""

    tech_names = [tech.name for tech in astra_output.shared_memory.technologies] or ["current stack"]
    top = gapfinder_output.opportunities[0]
    ids = top.supporting_evidence_ids
    top_gap = top.gaps[0].title if top.gaps else top.statement
    recs = [
        TechnologyRecommendation(
            area="AI Models",
            current_state=f"Project uses: {', '.join(tech_names[:5])}. Top gap '{top_gap}' has {len(ids)} supporting evidence items.",
            recommendation=f"Use model-assisted reasoning only where GapFinder evidence supports it. Force AI outputs to cite evidence IDs from the {len(ids)} collected items.",
            why=top.statement,
            benefits=[f"Improves explainability for '{top_gap}'", f"Reduces unsupported recommendations across {len(gapfinder_output.opportunities)} opportunities", "Supports enterprise review"],
            tradeoffs=["Requires stricter schemas", "May reduce open-ended generation"],
            priority=ImplementationPriority(level="Build Now", rationale=f"Evidence traceability is required — {len(ids)} evidence items need citation."),
            supporting_evidence_ids=ids,
        ),
        TechnologyRecommendation(
            area="Database",
            current_state=f"SQLite is used for agent persistence. Project declares {len(tech_names)} technologies: {', '.join(tech_names[:4])}.",
            recommendation=f"Keep SQLite for local runs. Design table boundaries for {len(astra_output.shared_memory.claims)} claims and {len(gapfinder_output.opportunities)} opportunities so migration is straightforward.",
            why=f"Evolution must persist recommendations for {len(astra_output.shared_memory.claims)} claims without creating a new database.",
            benefits=["Simple local persistence", "Repeatable tests", f"Clear migration path for {len(astra_output.shared_memory.claims)} claim tables"],
            tradeoffs=["Limited concurrent write scalability"],
            priority=ImplementationPriority(level="Build Later", rationale="Current database is sufficient until multi-user concurrency is required."),
            supporting_evidence_ids=ids,
        ),
        TechnologyRecommendation(
            area="Scalability",
            current_state=f"Pipeline produces structured outputs for {len(astra_output.shared_memory.claims)} claims across {len(gapfinder_output.opportunities)} opportunities.",
            recommendation=f"Introduce stable IDs across {len(ids)} evidence items, {len(gapfinder_output.opportunities)} gaps, and {len(astra_output.shared_memory.claims)} features.",
            why=f"GapFinder opportunities expose {len(ids)} supporting evidence IDs that can anchor the evolved roadmap.",
            benefits=[f"Better auditability across {len(gapfinder_output.opportunities)} opportunities", "Safer downstream automation", "Cleaner report generation"],
            tradeoffs=["Requires consistent ID management"],
            priority=ImplementationPriority(level="Build Now", rationale="Stable traceability supports all downstream agents."),
            supporting_evidence_ids=ids,
        ),
    ]
    if gapfinder_output.technology_gaps:
        tech_gap = gapfinder_output.technology_gaps[0]
        recs.append(
            TechnologyRecommendation(
                area="Architecture",
                current_state=f"Technology gap detected: '{tech_gap.title}' — competitor evidence does not use all {len(tech_names)} project technologies.",
                recommendation=f"Prioritize underused technologies only where they solve '{tech_gap.title}' and related GapFinder gaps.",
                why=tech_gap.description,
                benefits=[f"Sharper differentiation on '{tech_gap.title}'", "Lower speculative build risk"],
                tradeoffs=["Requires proof through prototypes"],
                priority=ImplementationPriority(level="Build Later", rationale="Prototype after foundational evidence traceability is in place."),
                supporting_evidence_ids=tech_gap.supporting_evidence_ids,
            )
        )
    return recs
