"""JSON parsing helpers for ASTRA."""

import json
import re
from typing import Any

from pydantic import ValidationError

from agents.astra.schema import AgentOutput


class AstraParseError(ValueError):
    """Raised when ASTRA output cannot be parsed or validated."""


def extract_json_object(text: str) -> dict[str, Any]:
    """Extract a JSON object from raw LLM text."""

    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise AstraParseError(f"Invalid JSON: {exc.msg}") from exc

    if not isinstance(parsed, dict):
        raise AstraParseError("ASTRA response must be a JSON object.")
    return parsed


def parse_agent_output(text: str) -> AgentOutput:
    """Parse and validate raw ASTRA output text."""

    try:
        return AgentOutput.model_validate(extract_json_object(text))
    except ValidationError as exc:
        raise AstraParseError(f"Schema validation failed: {exc}") from exc

