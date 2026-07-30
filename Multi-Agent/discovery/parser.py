"""Parser helpers for Discovery Agent."""

from agents.astra.schema import AgentOutput
from agents.discovery.schema import DiscoveryRequest


def parse_astra_output(payload: dict) -> DiscoveryRequest:
    """Validate raw payload as a Discovery request containing ASTRA output only."""

    return DiscoveryRequest.model_validate(payload)


def get_astra_output(request: DiscoveryRequest) -> AgentOutput:
    """Return the ASTRA output from a validated Discovery request."""

    return request.astra_output

