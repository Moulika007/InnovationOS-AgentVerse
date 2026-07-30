"""Validation logic for Critic Agent."""

from agents.critic.config import CriticSettings
from agents.critic.schema import CriticOutput, CriticRequest


class CriticValidationError(ValueError):
    """Raised when Critic input or output violates product constraints."""


def validate_request(request: CriticRequest, settings: CriticSettings) -> None:
    """Validate all previous-agent outputs before critique."""

    astra_id = request.astra_output.request_id
    if not request.astra_output.shared_memory.claims:
        raise CriticValidationError("ASTRA output must contain claims.")
    if request.discovery_output.astra_request_id != astra_id:
        raise CriticValidationError("Discovery output does not match ASTRA request ID.")
    if request.gapfinder_output.astra_request_id != astra_id:
        raise CriticValidationError("GapFinder output does not match ASTRA request ID.")
    if request.evolution_output.astra_request_id != astra_id:
        raise CriticValidationError("Evolution output does not match ASTRA request ID.")
    if request.gapfinder_output.discovery_request_id != request.discovery_output.request_id:
        raise CriticValidationError("GapFinder output does not match Discovery request ID.")
    if request.evolution_output.discovery_request_id != request.discovery_output.request_id:
        raise CriticValidationError("Evolution output does not match Discovery request ID.")
    if request.evolution_output.gapfinder_request_id != request.gapfinder_output.request_id:
        raise CriticValidationError("Evolution output does not match GapFinder request ID.")
    if not request.evolution_output.shared_memory or "evolution" not in request.evolution_output.shared_memory:
        raise CriticValidationError("Evolution shared memory is required.")
    if len(request.evolution_output.feature_changes) < settings.minimum_recommendations_required:
        raise CriticValidationError("Evolution output must contain feature recommendations.")

    evidence_ids = {
        item.embedding_id
        for collection in request.discovery_output.collections
        for item in collection.evidence
    }
    for opportunity in request.gapfinder_output.opportunities:
        supporting_ids = set(opportunity.supporting_evidence_ids)
        if supporting_ids and not supporting_ids.issubset(evidence_ids):
            raise CriticValidationError(f"GapFinder opportunity {opportunity.claim_id} references unknown evidence.")
    for feature in request.evolution_output.feature_changes:
        if feature.supporting_evidence_ids and not set(feature.supporting_evidence_ids).issubset(evidence_ids):
            raise CriticValidationError(f"Evolution feature '{feature.feature}' references unknown evidence.")


def validate_output(output: CriticOutput) -> None:
    """Validate Critic output beyond Pydantic types."""

    risks = (
        output.technical_risks
        + output.business_risks
        + output.security_risks
        + output.privacy_risks
        + output.architecture_risks
        + output.implementation_risks
    )
    if not risks:
        raise CriticValidationError("Critic must generate risks.")
    if not output.mitigation_strategies:
        raise CriticValidationError("Critic must generate mitigation strategies.")
    if len(output.readiness_scores) != 4:
        raise CriticValidationError("Critic must generate four readiness scores.")
    if "critic" not in output.shared_memory:
        raise CriticValidationError("Shared memory must include a critic section.")
