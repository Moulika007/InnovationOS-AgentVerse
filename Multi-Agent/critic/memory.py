"""Shared memory helpers for Critic Agent."""

from typing import Any

from agents.critic.schema import CriticOutput, Risk


def append_critic_memory(base_memory: dict[str, Any], output: CriticOutput) -> dict[str, Any]:
    """Append Critic findings to shared project memory."""

    memory = dict(base_memory)
    risks = _all_risks(output)
    memory["critic"] = {
        "risks": [risk.model_dump(mode="json") for risk in risks],
        "mitigations": [item.model_dump(mode="json") for item in output.mitigation_strategies],
        "scores": [item.model_dump(mode="json") for item in output.readiness_scores],
        "architecture_review": output.architecture_review.model_dump(mode="json"),
        "cost_analysis": [item.model_dump(mode="json") for item in output.cost_estimates],
        "confidence": output.confidence,
    }
    return memory


def _all_risks(output: CriticOutput) -> list[Risk]:
    return (
        output.technical_risks
        + output.business_risks
        + output.security_risks
        + output.privacy_risks
        + output.architecture_risks
        + output.implementation_risks
    )
