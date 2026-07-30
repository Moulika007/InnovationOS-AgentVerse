"""Shared memory helpers for Consensus & Innovation Advisor."""

from typing import Any

from agents.consensus.schema import ConsensusOutput


def append_consensus_memory(base_memory: dict[str, Any], output: ConsensusOutput) -> dict[str, Any]:
    """Append Consensus findings to shared project memory."""

    memory = dict(base_memory)
    memory["consensus"] = {
        "agreements": [item.model_dump(mode="json") for item in output.agreement_matrix],
        "conflicts": [item.model_dump(mode="json") for item in output.conflict_matrix],
        "optimized_project": output.final_optimized_project.model_dump(mode="json"),
        "innovation_advice": {
            "title": output.optimized_title.model_dump(mode="json"),
            "keywords": [item.model_dump(mode="json") for item in output.optimized_keywords],
            "features": [item.model_dump(mode="json") for item in output.optimized_features],
            "technologies": [item.model_dump(mode="json") for item in output.optimized_technologies],
            "architecture": output.optimized_architecture.model_dump(mode="json"),
            "business_model": [item.model_dump(mode="json") for item in output.optimized_business_model],
            "opportunities": [item.model_dump(mode="json") for item in output.innovation_opportunities],
            "competitive_differentiation": output.competitive_differentiation.model_dump(mode="json"),
        },
        "metrics": [item.model_dump(mode="json") for item in output.improvement_metrics],
        "executive_recommendation": output.executive_recommendation.model_dump(mode="json"),
        "confidence": output.confidence,
    }
    return memory

