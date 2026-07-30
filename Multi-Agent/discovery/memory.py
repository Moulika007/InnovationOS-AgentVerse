"""Memory helpers for Discovery Agent."""

from agents.discovery.schema import DiscoveryOutput, EvidenceCollection


def build_discovery_output(
    *,
    request_id: str,
    astra_request_id: str,
    collections: list[EvidenceCollection],
    warnings: list[str] | None = None,
) -> DiscoveryOutput:
    """Create the final Discovery Agent output."""

    return DiscoveryOutput(
        request_id=request_id,
        astra_request_id=astra_request_id,
        collections=collections,
        warnings=warnings or [],
    )

