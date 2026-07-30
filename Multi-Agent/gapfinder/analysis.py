"""Claim-level GapFinder orchestration."""

from agents.astra.schema import AgentOutput as AstraOutput
from agents.discovery.schema import DiscoveryOutput
from agents.gapfinder.config import GapFinderSettings
from agents.gapfinder.coverage import analyze_coverage
from agents.gapfinder.opportunity import build_opportunity
from agents.gapfinder.schema import GapAnalysis


def analyze_claims(
    astra_output: AstraOutput,
    discovery_output: DiscoveryOutput,
    settings: GapFinderSettings,
) -> list[GapAnalysis]:
    """Analyze every ASTRA claim against Discovery evidence."""

    collections_by_claim = {collection.claim.id: collection for collection in discovery_output.collections}
    analyses: list[GapAnalysis] = []
    for claim in astra_output.shared_memory.claims:
        collection = collections_by_claim[claim.id]
        coverage = analyze_coverage(collection, settings)
        opportunity = build_opportunity(astra_output, claim, collection, coverage)
        analyses.append(
            GapAnalysis(
                claim_id=claim.id,
                claim_text=claim.text,
                coverage=coverage,
                feature_gaps=[gap for gap in opportunity.gaps if gap.gap_type == "feature"],
                technology_gaps=[gap for gap in opportunity.gaps if gap.gap_type == "technology"],
                research_gaps=[gap for gap in opportunity.gaps if gap.gap_type == "research"],
                market_gaps=[gap for gap in opportunity.gaps if gap.gap_type == "market"],
                business_gaps=[gap for gap in opportunity.gaps if gap.gap_type == "business"],
                opportunity=opportunity,
            )
        )
    return analyses
