"""Shared project memory initialization for ASTRA."""

from agents.astra.schema import (
    AgentOutput,
    Claim,
    Keyword,
    ProjectMetadata,
    SharedProjectMemory,
    Stakeholder,
    Technology,
)


def build_shared_memory(
    *,
    metadata: ProjectMetadata,
    keywords: list[Keyword],
    claims: list[Claim],
    technologies: list[Technology],
    users: list[Stakeholder],
    summary: str,
    missing_information: list[str],
    confidence: float,
) -> SharedProjectMemory:
    """Create validated shared project memory."""

    return SharedProjectMemory(
        metadata=metadata,
        keywords=keywords,
        claims=claims,
        technologies=technologies,
        users=users,
        summary=summary,
        missing_information=missing_information,
        confidence=confidence,
    )


def build_agent_output(
    *,
    request_id: str,
    shared_memory: SharedProjectMemory,
    warnings: list[str] | None = None,
) -> AgentOutput:
    """Create the final ASTRA agent response."""

    return AgentOutput(request_id=request_id, shared_memory=shared_memory, warnings=warnings or [])

