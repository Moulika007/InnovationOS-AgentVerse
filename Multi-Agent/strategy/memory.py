"""Shared memory helpers for Strategy Agent."""

from typing import Any

from agents.strategy.schema import StrategyOutput


def append_strategy_memory(base_memory: dict[str, Any], output: StrategyOutput) -> dict[str, Any]:
    """Append Strategy findings to shared project memory."""

    memory = dict(base_memory)
    memory["strategy"] = {
        "architecture": output.architecture.model_dump(mode="json"),
        "roadmap": [item.model_dump(mode="json") for item in output.roadmap],
        "tasks": [item.model_dump(mode="json") for item in output.development_tasks],
        "deployment": output.deployment_plan.model_dump(mode="json"),
        "team": output.team_plan.model_dump(mode="json"),
        "infrastructure": output.infrastructure_plan.model_dump(mode="json"),
        "cost": [item.model_dump(mode="json") for item in output.cost_estimate],
        "metrics": [item.model_dump(mode="json") for item in output.kpis],
        "confidence": output.confidence,
    }
    return memory

