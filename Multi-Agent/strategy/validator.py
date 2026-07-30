"""Validation logic for Strategy Agent."""

from agents.strategy.config import StrategySettings
from agents.strategy.schema import StrategyOutput, StrategyRequest


class StrategyValidationError(ValueError):
    """Raised when Strategy input or output violates constraints."""


def validate_request(request: StrategyRequest, settings: StrategySettings) -> None:
    """Validate previous-agent outputs and cross-agent alignment."""

    astra_id = request.astra_output.request_id
    discovery_id = request.discovery_output.request_id
    gapfinder_id = request.gapfinder_output.request_id
    evolution_id = request.evolution_output.request_id

    if request.discovery_output.astra_request_id != astra_id:
        raise StrategyValidationError("Discovery output does not match ASTRA request ID.")
    if request.gapfinder_output.astra_request_id != astra_id or request.gapfinder_output.discovery_request_id != discovery_id:
        raise StrategyValidationError("GapFinder output does not match ASTRA and Discovery request IDs.")
    if (
        request.evolution_output.astra_request_id != astra_id
        or request.evolution_output.discovery_request_id != discovery_id
        or request.evolution_output.gapfinder_request_id != gapfinder_id
    ):
        raise StrategyValidationError("Evolution output does not match previous-agent request IDs.")
    if (
        request.critic_output.astra_request_id != astra_id
        or request.critic_output.discovery_request_id != discovery_id
        or request.critic_output.gapfinder_request_id != gapfinder_id
        or request.critic_output.evolution_request_id != evolution_id
    ):
        raise StrategyValidationError("Critic output does not match previous-agent request IDs.")

    if not request.astra_output.shared_memory.claims:
        raise StrategyValidationError("ASTRA output must contain claims.")
    if len(request.gapfinder_output.opportunities) < settings.minimum_opportunities_required:
        raise StrategyValidationError("GapFinder output must contain opportunities.")
    if not request.evolution_output.feature_changes and not request.evolution_output.architecture_changes:
        raise StrategyValidationError("Evolution output must contain feature or architecture recommendations.")
    if len(_all_risk_ids(request)) < settings.minimum_risks_required:
        raise StrategyValidationError("Critic output must contain risks.")
    if "critic" not in request.critic_output.shared_memory:
        raise StrategyValidationError("Shared memory must include a critic section before Strategy runs.")


def validate_output(output: StrategyOutput) -> None:
    """Validate Strategy output beyond Pydantic types."""

    if len(output.roadmap) != 4:
        raise StrategyValidationError("Strategy must generate exactly four roadmap phases.")
    if len(output.technology_stack) != 14:
        raise StrategyValidationError("Strategy must generate all required technology recommendation areas.")
    if not output.development_tasks:
        raise StrategyValidationError("Strategy must generate development tasks.")
    if "strategy" not in output.shared_memory:
        raise StrategyValidationError("Shared memory must include a strategy section.")


def _all_risk_ids(request: StrategyRequest) -> set[str]:
    risks = (
        request.critic_output.technical_risks
        + request.critic_output.business_risks
        + request.critic_output.security_risks
        + request.critic_output.privacy_risks
        + request.critic_output.architecture_risks
        + request.critic_output.implementation_risks
    )
    return {risk.id for risk in risks}
