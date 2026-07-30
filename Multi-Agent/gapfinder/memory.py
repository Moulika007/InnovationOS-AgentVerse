"""Shared memory helpers for GapFinder."""

from typing import Any

from agents.astra.schema import AgentOutput as AstraOutput
from agents.gapfinder.schema import GapAnalysis, Opportunity


def append_gapfinder_memory(astra_output: AstraOutput, analyses: list[GapAnalysis]) -> dict[str, Any]:
    """Append GapFinder findings to serialized shared project memory."""

    opportunities = [analysis.opportunity for analysis in analyses]
    memory = astra_output.shared_memory.model_dump(mode="json")
    memory["gapfinder"] = {
        "coverage": [analysis.coverage.model_dump(mode="json") for analysis in analyses],
        "gaps": [gap.model_dump(mode="json") for analysis in analyses for gap in analysis.opportunity.gaps],
        "opportunities": [_opportunity_memory(opportunity) for opportunity in opportunities],
        "scores": [opportunity.score.model_dump(mode="json") for opportunity in opportunities],
        "priority": [opportunity.priority.model_dump(mode="json") for opportunity in opportunities],
        "confidence": _overall_confidence(opportunities),
    }
    return memory


def _opportunity_memory(opportunity: Opportunity) -> dict[str, Any]:
    return {
        "claim_id": opportunity.claim_id,
        "statement": opportunity.statement,
        "score": opportunity.score.score,
        "priority": opportunity.priority.level,
        "confidence": opportunity.confidence,
        "supporting_evidence_ids": opportunity.supporting_evidence_ids,
        "supporting_urls": opportunity.supporting_urls,
    }


def _overall_confidence(opportunities: list[Opportunity]) -> float:
    if not opportunities:
        return 0.0
    return round(sum(item.confidence for item in opportunities) / len(opportunities), 2)
