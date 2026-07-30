"""Configuration for ASTRA."""

import os
from functools import lru_cache

from pydantic import BaseModel, ConfigDict, Field


class AstraSettings(BaseModel):
    """Runtime settings loaded from environment variables."""

    model_config = ConfigDict(protected_namespaces=())

    llm_provider: str = Field(
        default="deterministic",
        description="LLM provider. Use 'openai' for LangChain OpenAI invocation or 'deterministic' for local extraction.",
    )
    openai_api_key: str | None = Field(default=None, description="OpenAI API key for LangChain OpenAI.")
    model_name: str = Field(default="gpt-4o-mini", description="Model name used by the LLM provider.")
    request_timeout_seconds: float = Field(default=30.0, description="LLM request timeout in seconds.")
    max_retries: int = Field(default=1, description="Number of structured-output retries after parse failure.")
    temperature: float = Field(default=0.0, description="LLM temperature. ASTRA should be deterministic.")


@lru_cache
def get_settings() -> AstraSettings:
    """Return cached ASTRA settings."""

    return AstraSettings(
        llm_provider=os.getenv("ASTRA_LLM_PROVIDER", "deterministic"),
        openai_api_key=os.getenv("ASTRA_OPENAI_API_KEY"),
        model_name=os.getenv("ASTRA_MODEL_NAME", "gpt-4o-mini"),
        request_timeout_seconds=float(os.getenv("ASTRA_REQUEST_TIMEOUT_SECONDS", "30")),
        max_retries=int(os.getenv("ASTRA_MAX_RETRIES", "1")),
        temperature=float(os.getenv("ASTRA_TEMPERATURE", "0")),
    )
