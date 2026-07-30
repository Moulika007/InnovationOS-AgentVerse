"""Core ASTRA service implementation."""

import json
import logging
import re
from abc import ABC, abstractmethod

from agents.astra.config import AstraSettings
from agents.astra.memory import build_agent_output, build_shared_memory
from agents.astra.parser import AstraParseError, parse_agent_output
from agents.astra.prompt import DEVELOPER_PROMPT, OUTPUT_INSTRUCTIONS, RETRY_PROMPT, SCHEMA_INSTRUCTIONS, SYSTEM_PROMPT
from agents.astra.schema import (
    AgentOutput,
    AstraRequest,
    Claim,
    Keyword,
    LLMUsage,
    ProjectMetadata,
    Stakeholder,
    Technology,
)
from agents.astra.utils import split_terms, unique_preserve_order
from agents.astra.validator import AstraValidationError, validate_output, validate_request

logger = logging.getLogger(__name__)


class AstraProviderError(RuntimeError):
    """Raised when an ASTRA provider fails."""


class AstraAnalyzer(ABC):
    """Provider interface for ASTRA analysis."""

    @abstractmethod
    def analyze(self, request: AstraRequest, request_id: str) -> tuple[AgentOutput, LLMUsage]:
        """Analyze a project idea and return structured output."""


class LangChainAstraAnalyzer(AstraAnalyzer):
    """LangChain-backed ASTRA analyzer."""

    def __init__(self, settings: AstraSettings) -> None:
        self.settings = settings
        if not settings.openai_api_key:
            raise AstraProviderError("ASTRA_OPENAI_API_KEY is required when ASTRA_LLM_PROVIDER=openai.")

    def analyze(self, request: AstraRequest, request_id: str) -> tuple[AgentOutput, LLMUsage]:
        """Invoke an LLM through LangChain and parse strict JSON output."""

        try:
            from langchain_core.output_parsers import JsonOutputParser
            from langchain_core.prompts import PromptTemplate
            from langchain_openai import ChatOpenAI
            from pydantic import SecretStr
        except ImportError as exc:
            raise AstraProviderError("LangChain OpenAI dependencies are not installed.") from exc

        parser = JsonOutputParser()
        prompt = PromptTemplate(
            template=(
                "{system_prompt}\n\n{developer_prompt}\n\n{schema_instructions}\n\n"
                "{output_instructions}\n\nRequest ID: {request_id}\nProject Input JSON:\n{project_input}"
            ),
            input_variables=[
                "system_prompt",
                "developer_prompt",
                "schema_instructions",
                "output_instructions",
                "request_id",
                "project_input",
            ],
        )
        llm = ChatOpenAI(
            api_key=SecretStr(self.settings.openai_api_key),
            model=self.settings.model_name,
            temperature=self.settings.temperature,
            timeout=self.settings.request_timeout_seconds,
        )

        project_input = request.model_dump_json(indent=2)
        rendered = prompt.format(
            system_prompt=SYSTEM_PROMPT,
            developer_prompt=DEVELOPER_PROMPT,
            schema_instructions=SCHEMA_INSTRUCTIONS,
            output_instructions=OUTPUT_INSTRUCTIONS,
            request_id=request_id,
            project_input=project_input,
        )

        last_error: Exception | None = None
        usage = LLMUsage()
        for attempt in range(self.settings.max_retries + 1):
            try:
                content = rendered if attempt == 0 else f"{rendered}\n\n{RETRY_PROMPT}\nError: {last_error}"
                response = llm.invoke(content)
                raw_text = response.content if isinstance(response.content, str) else json.dumps(response.content)
                parser.parse(raw_text)
                output = parse_agent_output(raw_text)
                usage_metadata = getattr(response, "usage_metadata", None) or {}
                usage = LLMUsage(
                    prompt_tokens=usage_metadata.get("input_tokens"),
                    completion_tokens=usage_metadata.get("output_tokens"),
                    raw=dict(usage_metadata),
                )
                return output, usage
            except Exception as exc:
                last_error = exc

        raise AstraProviderError(f"LLM output failed validation after retry: {last_error}")


class DeterministicAstraAnalyzer(AstraAnalyzer):
    """Local deterministic analyzer for tests and offline development."""

    DOMAIN_RULES: list[tuple[str, str, str, str, list[str]]] = [
        ("ai", "Artificial Intelligence", "Software", "AI Systems", ["ai", "agent", "llm", "machine learning", "automation"]),
        ("health", "Healthcare", "Healthcare", "Clinical AI", ["diagnosis", "disease", "patient", "medical", "clinic"]),
        ("education", "Education", "EdTech", "Learning Analytics", ["student", "learn", "course", "teacher", "education"]),
        ("automotive", "Automotive", "Mobility", "Vehicle Intelligence", ["vehicle", "car", "driver", "fleet", "automotive"]),
        ("finance", "Finance", "FinTech", "Financial Risk", ["finance", "bank", "payment", "fraud", "investment"]),
        ("agriculture", "Agriculture", "AgriTech", "Farm Intelligence", ["crop", "farm", "soil", "agriculture", "harvest"]),
    ]

    TECH_RULES: dict[str, str] = {
        "AI": "AI",
        "ML": "AI",
        "LLM": "AI",
        "LangChain": "AI Framework",
        "LangGraph": "AI Orchestration",
        "FastAPI": "Backend",
        "React": "Frontend",
        "Next.js": "Frontend",
        "PostgreSQL": "Database",
        "SQLite": "Database",
        "FAISS": "Vector Database",
        "IoT": "IoT",
        "Blockchain": "Distributed Systems",
        "Python": "Programming Language",
    }

    SEMANTIC_KEYWORDS: dict[str, list[str]] = {
        "Healthcare": ["Diagnosis", "Healthcare AI", "Clinical Decision Support", "Medical ML"],
        "Education": ["Personalized Learning", "Student Success", "Learning Platform", "Academic Analytics"],
        "Automotive": ["Mobility Intelligence", "Driver Assistance", "Connected Vehicles", "Fleet Optimization"],
        "Finance": ["Risk Analytics", "Fraud Detection", "Financial Automation", "Decision Intelligence"],
        "Agriculture": ["Precision Agriculture", "Crop Monitoring", "Farm Analytics", "AgriTech"],
        "Artificial Intelligence": ["Autonomous Agents", "Knowledge Extraction", "Decision Support", "AI Workflow"],
    }

    def analyze(self, request: AstraRequest, request_id: str) -> tuple[AgentOutput, LLMUsage]:
        """Build strict ASTRA output from the submitted text."""

        text = self._combined_text(request)
        domain, industry, sub_domain = self._classify(text)
        metadata = ProjectMetadata(
            project_title=request.project_title,
            domain=domain,
            industry=industry,
            sub_domain=sub_domain,
            business_category=self._business_category(text),
            maturity=self._maturity(text),
            problem=request.problem_statement,
            proposed_solution=self._solution(request),
            objectives=request.goals or self._objectives(request),
            expected_outputs=self._expected_outputs(request),
        )
        keywords = self._keywords(request, domain)
        claims = self._claims(request)
        technologies = self._technologies(request, text)
        users = self._stakeholders(request, domain)
        missing_information = self._missing_information(request)
        confidence = self._confidence(request, missing_information)
        summary = self._summary(request, domain)
        shared_memory = build_shared_memory(
            metadata=metadata,
            keywords=keywords,
            claims=claims,
            technologies=technologies,
            users=users,
            summary=summary,
            missing_information=missing_information,
            confidence=confidence,
        )
        return build_agent_output(request_id=request_id, shared_memory=shared_memory), LLMUsage()

    def _combined_text(self, request: AstraRequest) -> str:
        return " ".join(
            [request.project_title, request.problem_statement, *request.features, *request.goals, *request.tech_stack_hint]
        ).lower()

    def _classify(self, text: str) -> tuple[str, str, str]:
        scores: list[tuple[int, str, str, str]] = []
        for _, domain, industry, sub_domain, terms in self.DOMAIN_RULES:
            score = sum(1 for term in terms if term in text)
            scores.append((score, domain, industry, sub_domain))
        score, domain, industry, sub_domain = max(scores, key=lambda item: item[0])
        if score == 0:
            return "General Software", "Technology", "Digital Product"
        return domain, industry, sub_domain

    def _business_category(self, text: str) -> str:
        if "platform" in text:
            return "Platform"
        if "dashboard" in text or "report" in text:
            return "Analytics Product"
        if "api" in text:
            return "API Product"
        if "app" in text:
            return "Application"
        return "Software Product"

    def _maturity(self, text: str) -> str:
        if "production" in text or "deployed" in text:
            return "Production"
        if "mvp" in text:
            return "MVP"
        if "prototype" in text:
            return "Prototype"
        if "research" in text:
            return "Research"
        return "Idea"

    def _solution(self, request: AstraRequest) -> str:
        if request.features:
            return f"{request.project_title} proposes {', '.join(request.features[:4])}."
        return f"{request.project_title} proposes a software solution for the stated problem."

    def _objectives(self, request: AstraRequest) -> list[str]:
        objectives = [f"Address the problem: {request.problem_statement}"]
        objectives.extend(f"Deliver {feature}" for feature in request.features[:3])
        return objectives

    def _expected_outputs(self, request: AstraRequest) -> list[str]:
        outputs = [feature for feature in request.features if self._looks_like_output(feature)]
        outputs.extend(goal for goal in request.goals if self._looks_like_output(goal))
        return unique_preserve_order(outputs) or ["Structured project understanding"]

    def _looks_like_output(self, value: str) -> bool:
        return bool(re.search(r"\b(report|dashboard|api|analysis|recommendation|prediction|plan|summary)\b", value, re.I))

    def _keywords(self, request: AstraRequest, domain: str) -> list[Keyword]:
        exact_terms = split_terms(" ".join([request.project_title, request.problem_statement, *request.features]))
        exact = [term.strip(" .,:;!?") for term in exact_terms if len(term.strip(" .,:;!?")) > 3][:12]
        semantic = self.SEMANTIC_KEYWORDS.get(domain, ["Requirements Analysis", "Decision Support", "Product Intelligence"])
        keywords: list[Keyword] = []
        for term in unique_preserve_order(exact):
            keywords.append(Keyword(term=term, category="exact", relevance=0.82))
        for term in semantic:
            keywords.append(Keyword(term=term, category="semantic", relevance=0.76))
        return keywords[:18]

    def _claims(self, request: AstraRequest) -> list[Claim]:
        raw_claims: list[tuple[str, str]] = [("problem_statement", request.problem_statement)]
        raw_claims.extend(("features", feature) for feature in request.features)
        raw_claims.extend(("goals", goal) for goal in request.goals)
        if not request.features:
            raw_claims.append(("project_title", f"{request.project_title} addresses the submitted problem"))

        claims: list[Claim] = []
        for index, (source, text) in enumerate(raw_claims, start=1):
            cleaned = text.strip().rstrip(".")
            claims.append(
                Claim(
                    id=f"CLM-{index:03d}",
                    text=cleaned,
                    source_field=source,
                    verifiability="Check whether external evidence supports this single statement.",
                )
            )
        return claims

    def _technologies(self, request: AstraRequest, text: str) -> list[Technology]:
        technologies: list[Technology] = []
        for hint in request.tech_stack_hint:
            technologies.append(
                Technology(name=hint, category=self.TECH_RULES.get(hint, "Technology"), explicit=True, evidence="tech_stack_hint")
            )
        for name, category in self.TECH_RULES.items():
            if re.search(rf"\b{re.escape(name.lower())}\b", text) and name.lower() not in {
                tech.name.lower() for tech in technologies
            }:
                technologies.append(Technology(name=name, category=category, explicit=True, evidence=f"mentioned: {name}"))
        if "predict" in text and "ML" not in {tech.name for tech in technologies}:
            technologies.append(Technology(name="Machine Learning", category="AI", explicit=False, evidence="prediction capability implied"))
        return technologies

    def _stakeholders(self, request: AstraRequest, domain: str) -> list[Stakeholder]:
        users = [
            Stakeholder(name=user, role="target_user", description=f"Intended user group for {request.project_title}.")
            for user in request.target_users
        ]
        if users:
            return users
        defaults = {
            "Healthcare": ["Patients", "Clinicians"],
            "Education": ["Students", "Teachers"],
            "Automotive": ["Drivers", "Fleet Operators"],
            "Finance": ["Finance Teams", "Customers"],
            "Agriculture": ["Farmers", "Agronomists"],
        }
        return [
            Stakeholder(name=user, role="beneficiary", description="Inferred beneficiary from the project domain.")
            for user in defaults.get(domain, ["Product Users"])
        ]

    def _missing_information(self, request: AstraRequest) -> list[str]:
        missing = []
        if not request.features:
            missing.append("Features")
        if not request.target_users:
            missing.append("Target Users")
        if not request.goals:
            missing.append("Goals")
        if not request.tech_stack_hint:
            missing.append("Tech Stack Hint")
        return missing

    def _confidence(self, request: AstraRequest, missing_information: list[str]) -> float:
        score = 0.35
        score += min(len(request.problem_statement.split()) / 60, 0.2)
        score += 0.15 if request.features else 0
        score += 0.15 if request.target_users else 0
        score += 0.1 if request.goals else 0
        score += 0.05 if request.tech_stack_hint else 0
        score -= len(missing_information) * 0.03
        return round(max(0.05, min(score, 0.95)), 2)

    def _summary(self, request: AstraRequest, domain: str) -> str:
        users = ", ".join(request.target_users) if request.target_users else "its intended users"
        features = ", ".join(request.features[:3]) if request.features else "a focused software workflow"
        summary = (
            f"{request.project_title} is a {domain.lower()} project for {users}. "
            f"It addresses this problem: {request.problem_statement}. "
            f"The proposed solution centers on {features}."
        )
        words = summary.split()
        return " ".join(words[:150])


class AstraService:
    """Application service for running ASTRA."""

    def __init__(self, analyzer: AstraAnalyzer, settings: AstraSettings) -> None:
        self.analyzer = analyzer
        self.settings = settings

    def run(self, request: AstraRequest, request_id: str) -> tuple[AgentOutput, LLMUsage]:
        """Validate input, run analyzer, validate output."""

        validate_request(request)
        output, usage = self.analyzer.analyze(request, request_id)
        validate_output(output)
        return output, usage


def build_analyzer(settings: AstraSettings) -> AstraAnalyzer:
    """Build the configured ASTRA analyzer."""

    provider = settings.llm_provider.lower()
    if provider == "openai":
        return LangChainAstraAnalyzer(settings)
    if provider == "deterministic":
        return DeterministicAstraAnalyzer()
    raise AstraProviderError(f"Unsupported ASTRA_LLM_PROVIDER: {settings.llm_provider}")

