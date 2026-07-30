"""Validation logic for GapFinder."""

from agents.gapfinder.config import GapFinderSettings
from agents.gapfinder.schema import GapFinderRequest, GapFinderOutput


class GapFinderValidationError(ValueError):
    """Raised when GapFinder input or output violates product constraints."""


def validate_request(request: GapFinderRequest, settings: GapFinderSettings) -> None:
    """Validate that ASTRA and Discovery outputs contain aligned, usable evidence."""

    astra_claims = {claim.id for claim in request.astra_output.shared_memory.claims}
    if not astra_claims:
        raise GapFinderValidationError("ASTRA output must contain claims.")
    if not request.discovery_output.collections:
        raise GapFinderValidationError("Discovery output must contain evidence collections.")
    if request.discovery_output.astra_request_id != request.astra_output.request_id:
        raise GapFinderValidationError("Discovery output does not match ASTRA request ID.")

    discovered_claims = {collection.claim.id for collection in request.discovery_output.collections}
    missing = astra_claims - discovered_claims
    if missing:
        raise GapFinderValidationError(f"Discovery output is missing claims: {', '.join(sorted(missing))}.")

    for collection in request.discovery_output.collections:
        if collection.claim.id not in astra_claims:
            raise GapFinderValidationError(f"Discovery includes unknown claim ID: {collection.claim.id}.")
        for item in collection.evidence:
            if item.claim_id != collection.claim.id:
                raise GapFinderValidationError(f"Evidence claim ID mismatch for claim {collection.claim.id}.")
            if item.similarity_score < 0 or item.similarity_score > 1:
                raise GapFinderValidationError(f"Invalid similarity score for claim {collection.claim.id}.")
            if not item.title.strip() or not str(item.url):
                raise GapFinderValidationError(f"Evidence title and URL are required for claim {collection.claim.id}.")


def validate_output(output: GapFinderOutput) -> None:
    """Validate GapFinder output beyond Pydantic types."""

    if not output.claim_analysis:
        raise GapFinderValidationError("GapFinder must analyze at least one claim.")
    if not output.opportunities:
        raise GapFinderValidationError("GapFinder must generate at least one opportunity.")
    if "gapfinder" not in output.shared_memory:
        raise GapFinderValidationError("Shared memory must include a gapfinder section.")
