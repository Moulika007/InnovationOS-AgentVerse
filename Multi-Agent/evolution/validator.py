"""Validation logic for Evolution Agent."""

from agents.evolution.config import EvolutionSettings
from agents.evolution.schema import EvolutionOutput, EvolutionRequest


class EvolutionValidationError(ValueError):
    """Raised when Evolution input or output violates product constraints."""


def validate_request(request: EvolutionRequest, settings: EvolutionSettings) -> None:
    """Validate previous-agent outputs and cross-agent alignment."""

    astra_claims = {claim.id for claim in request.astra_output.shared_memory.claims}
    if not astra_claims:
        raise EvolutionValidationError("ASTRA output must contain claims.")
    if request.discovery_output.astra_request_id != request.astra_output.request_id:
        raise EvolutionValidationError("Discovery output does not match ASTRA request ID.")
    if request.gapfinder_output.astra_request_id != request.astra_output.request_id:
        raise EvolutionValidationError("GapFinder output does not match ASTRA request ID.")
    if request.gapfinder_output.discovery_request_id != request.discovery_output.request_id:
        raise EvolutionValidationError("GapFinder output does not match Discovery request ID.")
    if len(request.gapfinder_output.opportunities) < settings.minimum_opportunities_required:
        raise EvolutionValidationError("GapFinder output must contain opportunities.")
    if not request.discovery_output.collections:
        raise EvolutionValidationError("Discovery output must contain evidence collections.")

    discovery_claims = {collection.claim.id for collection in request.discovery_output.collections}
    gapfinder_claims = {analysis.claim_id for analysis in request.gapfinder_output.claim_analysis}
    if astra_claims - discovery_claims:
        missing = ", ".join(sorted(astra_claims - discovery_claims))
        raise EvolutionValidationError(f"Discovery output is missing claims: {missing}.")
    if astra_claims - gapfinder_claims:
        missing = ", ".join(sorted(astra_claims - gapfinder_claims))
        raise EvolutionValidationError(f"GapFinder output is missing claim analyses: {missing}.")

    evidence_ids = {
        item.embedding_id
        for collection in request.discovery_output.collections
        for item in collection.evidence
    }
    for opportunity in request.gapfinder_output.opportunities:
        supporting_ids = set(opportunity.supporting_evidence_ids)
        unknown = supporting_ids - evidence_ids
        if supporting_ids and unknown:
            raise EvolutionValidationError(
                f"GapFinder opportunity references unknown evidence IDs: {', '.join(sorted(unknown))}."
            )


def validate_output(output: EvolutionOutput) -> None:
    """Validate Evolution output beyond Pydantic types."""

    if len(output.evolution_versions) != 4:
        raise EvolutionValidationError("Evolution must generate exactly four versions.")
    if not output.feature_changes:
        raise EvolutionValidationError("Evolution must generate feature recommendations.")
    if not output.architecture_changes:
        raise EvolutionValidationError("Evolution must generate architecture recommendations.")
    if "evolution" not in output.shared_memory:
        raise EvolutionValidationError("Shared memory must include an evolution section.")
