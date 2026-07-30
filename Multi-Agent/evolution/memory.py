"""Shared memory helpers for Evolution Agent."""

from typing import Any

from agents.evolution.schema import EvolutionOutput


def append_evolution_memory(base_memory: dict[str, Any], output: EvolutionOutput) -> dict[str, Any]:
    """Append Evolution findings to shared project memory."""

    memory = dict(base_memory)
    memory["evolution"] = {
        "versions": [item.model_dump(mode="json") for item in output.evolution_versions],
        "feature_changes": [item.model_dump(mode="json") for item in output.feature_changes],
        "technology_changes": [item.model_dump(mode="json") for item in output.technology_changes],
        "architecture_changes": [item.model_dump(mode="json") for item in output.architecture_changes],
        "workflow_changes": [item.model_dump(mode="json") for item in output.workflow_changes],
        "innovation_opportunities": [item.model_dump(mode="json") for item in output.innovation_opportunities],
        "implementation_priority": [item.model_dump(mode="json") for item in output.implementation_priority],
        "score": output.evolution_score.model_dump(mode="json"),
        "confidence": output.confidence,
    }
    return memory
