"""Validation logic for ASTRA requests and outputs."""

from agents.astra.schema import AgentOutput, AstraRequest


class AstraValidationError(ValueError):
    """Raised when ASTRA input or output violates product constraints."""


def validate_request(request: AstraRequest) -> None:
    """Validate request-level business rules."""

    if len(request.problem_statement.split()) < 3:
        raise AstraValidationError("Problem statement must be specific enough to analyze.")


def validate_output(output: AgentOutput) -> None:
    """Validate ASTRA output beyond Pydantic types."""

    memory = output.shared_memory
    summary_words = memory.summary.split()
    if len(summary_words) > 150:
        raise AstraValidationError("Summary must be 150 words or fewer.")
    if not memory.claims:
        raise AstraValidationError("At least one atomic claim is required.")
    if not memory.keywords:
        raise AstraValidationError("At least one keyword is required.")
    if memory.confidence < 0 or memory.confidence > 1:
        raise AstraValidationError("Confidence must be between 0 and 1.")

