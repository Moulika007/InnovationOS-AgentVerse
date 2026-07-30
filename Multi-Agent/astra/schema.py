"""Pydantic schemas for ASTRA input, output, and project memory."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


MaturityStage = Literal["Idea", "Research", "Prototype", "MVP", "Production"]


class AstraRequest(BaseModel):
    """Unstructured project idea submitted by a user."""

    model_config = ConfigDict(extra="forbid")

    project_title: str = Field(..., min_length=1, description="Name or short title of the project idea.")
    problem_statement: str = Field(..., min_length=1, description="Problem the project is intended to solve.")
    features: list[str] = Field(default_factory=list, description="Optional list of described product features.")
    target_users: list[str] = Field(default_factory=list, description="Optional list of intended target users.")
    goals: list[str] = Field(default_factory=list, description="Optional list of project goals.")
    tech_stack_hint: list[str] = Field(default_factory=list, description="Optional technologies mentioned by the user.")

    @field_validator("project_title", "problem_statement")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        """Reject required text fields that become empty after trimming."""

        stripped = value.strip()
        if not stripped:
            raise ValueError("Field cannot be empty.")
        return stripped

    @field_validator("features", "target_users", "goals", "tech_stack_hint")
    @classmethod
    def clean_string_list(cls, values: list[str]) -> list[str]:
        """Trim optional list entries and remove empty values."""

        return [item.strip() for item in values if item and item.strip()]


class ProjectMetadata(BaseModel):
    """Core classification and framing of the project idea."""

    project_title: str = Field(..., description="Canonical project title from the user input.")
    domain: str = Field(..., description="Primary knowledge or solution domain.")
    industry: str = Field(..., description="Industry where the project is likely to be used.")
    sub_domain: str = Field(..., description="More specific problem or application area.")
    business_category: str = Field(..., description="Business model or product category.")
    maturity: MaturityStage = Field(..., description="Current maturity stage inferred from the input.")
    problem: str = Field(..., description="Concise statement of the user problem.")
    proposed_solution: str = Field(..., description="Concise statement of the proposed solution.")
    objectives: list[str] = Field(default_factory=list, description="Project objectives extracted from the idea.")
    expected_outputs: list[str] = Field(default_factory=list, description="Outputs or deliverables the project expects to produce.")


class Claim(BaseModel):
    """A single independently verifiable claim about the project."""

    id: str = Field(..., description="Stable claim identifier, such as CLM-001.")
    text: str = Field(..., description="Atomic claim written as one verifiable statement.")
    source_field: str = Field(..., description="Input field that supports this claim.")
    verifiability: str = Field(..., description="How a downstream agent could verify the claim.")


class Keyword(BaseModel):
    """A relevant exact or semantic keyword."""

    term: str = Field(..., description="Keyword or phrase.")
    category: Literal["exact", "semantic", "domain", "business", "technical"] = Field(
        ..., description="Keyword category."
    )
    relevance: float = Field(..., ge=0.0, le=1.0, description="Relative relevance score from 0 to 1.")


class Technology(BaseModel):
    """Technology explicitly mentioned or strongly implied by the idea."""

    name: str = Field(..., description="Technology, framework, method, or technical concept.")
    category: str = Field(..., description="Technology category, such as AI, Backend, Database, IoT, or Data.")
    explicit: bool = Field(..., description="Whether the technology was explicitly named in the user input.")
    evidence: str = Field(..., description="Short input phrase or rationale supporting the extraction.")


class Stakeholder(BaseModel):
    """Person, group, or organization affected by the project."""

    name: str = Field(..., description="Stakeholder name.")
    role: Literal["target_user", "stakeholder", "beneficiary"] = Field(..., description="Stakeholder role.")
    description: str = Field(..., description="Why this stakeholder matters to the project.")


class SharedProjectMemory(BaseModel):
    """Structured memory passed to downstream InnovationOS agents."""

    metadata: ProjectMetadata = Field(..., description="Project metadata and classification.")
    keywords: list[Keyword] = Field(default_factory=list, description="Exact and semantic keywords.")
    claims: list[Claim] = Field(default_factory=list, description="Atomic project claims.")
    technologies: list[Technology] = Field(default_factory=list, description="Extracted technologies.")
    users: list[Stakeholder] = Field(default_factory=list, description="Users, stakeholders, and beneficiaries.")
    summary: str = Field(..., max_length=1200, description="Project summary of no more than 150 words.")
    missing_information: list[str] = Field(default_factory=list, description="Important missing input fields.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Completeness-based confidence score.")


class AgentOutput(BaseModel):
    """Final strict JSON response produced by ASTRA."""

    agent: Literal["ASTRA"] = Field(default="ASTRA", description="Agent name.")
    version: str = Field(default="0.1.0", description="ASTRA schema and implementation version.")
    request_id: str = Field(..., description="Unique request identifier for tracing.")
    shared_memory: SharedProjectMemory = Field(..., description="Initialized shared project memory.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal validation or extraction warnings.")


class LLMUsage(BaseModel):
    """Token usage reported by an LLM provider when available."""

    prompt_tokens: int | None = Field(default=None, description="Prompt token count.")
    completion_tokens: int | None = Field(default=None, description="Completion token count.")
    raw: dict[str, Any] = Field(default_factory=dict, description="Raw provider usage metadata.")

