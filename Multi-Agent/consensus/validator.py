"""Validation logic for Consensus & Innovation Advisor."""

from agents.consensus.config import ConsensusSettings
from agents.consensus.schema import ConsensusOutput, ConsensusRequest


class ConsensusValidationError(ValueError):
    """Raised when Consensus input or output violates constraints."""


def validate_request(request: ConsensusRequest, settings: ConsensusSettings) -> None:
    """Validate previous-agent outputs and shared memory completeness."""

    astra_id = request.astra_output.request_id
    discovery_id = request.discovery_output.request_id
    gapfinder_id = request.gapfinder_output.request_id
    evolution_id = request.evolution_output.request_id
    critic_id = request.critic_output.request_id

    if request.discovery_output.astra_request_id != astra_id:
        raise ConsensusValidationError("Discovery output does not match ASTRA request ID.")
    if request.gapfinder_output.astra_request_id != astra_id or request.gapfinder_output.discovery_request_id != discovery_id:
        raise ConsensusValidationError("GapFinder output does not match ASTRA and Discovery request IDs.")
    if (
        request.evolution_output.astra_request_id != astra_id
        or request.evolution_output.discovery_request_id != discovery_id
        or request.evolution_output.gapfinder_request_id != gapfinder_id
    ):
        raise ConsensusValidationError("Evolution output does not match previous-agent request IDs.")
    if (
        request.critic_output.astra_request_id != astra_id
        or request.critic_output.discovery_request_id != discovery_id
        or request.critic_output.gapfinder_request_id != gapfinder_id
        or request.critic_output.evolution_request_id != evolution_id
    ):
        raise ConsensusValidationError("Critic output does not match previous-agent request IDs.")
    if (
        request.strategy_output.astra_request_id != astra_id
        or request.strategy_output.discovery_request_id != discovery_id
        or request.strategy_output.gapfinder_request_id != gapfinder_id
        or request.strategy_output.evolution_request_id != evolution_id
        or request.strategy_output.critic_request_id != critic_id
    ):
        raise ConsensusValidationError("Strategy output does not match previous-agent request IDs.")

    if not request.astra_output.shared_memory.claims:
        raise ConsensusValidationError("ASTRA output must contain claims.")
    if not request.discovery_output.collections:
        raise ConsensusValidationError("Discovery output must contain evidence collections.")
    if not request.gapfinder_output.opportunities:
        raise ConsensusValidationError("GapFinder output must contain opportunities.")
    if not request.evolution_output.feature_changes:
        raise ConsensusValidationError("Evolution output must contain feature recommendations.")
    if not request.critic_output.mitigation_strategies:
        raise ConsensusValidationError("Critic output must contain mitigation strategies.")
    if not request.strategy_output.development_tasks:
        raise ConsensusValidationError("Strategy output must contain development tasks.")

    memory = request.strategy_output.shared_memory
    required_sections = {"gapfinder", "evolution", "critic", "strategy"}
    missing = required_sections - set(memory)
    if missing:
        raise ConsensusValidationError(f"Shared memory is missing sections: {', '.join(sorted(missing))}.")
    if len(required_sections & set(memory)) < settings.minimum_shared_memory_sections:
        raise ConsensusValidationError("Shared memory is incomplete before Consensus.")


def validate_output(output: ConsensusOutput) -> None:
    """Validate Consensus output beyond Pydantic types."""

    if not output.opinion_matrix:
        raise ConsensusValidationError("Consensus must generate an opinion matrix.")
    if not output.agreement_matrix:
        raise ConsensusValidationError("Consensus must generate agreements.")
    if not output.conflict_resolutions:
        raise ConsensusValidationError("Consensus must generate conflict resolutions.")
    if not output.optimized_features:
        raise ConsensusValidationError("Consensus must generate feature optimizations.")
    if not output.improvement_metrics:
        raise ConsensusValidationError("Consensus must generate improvement metrics.")
    if "consensus" not in output.shared_memory:
        raise ConsensusValidationError("Shared memory must include a consensus section.")

