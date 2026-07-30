"""Core Evolution Agent service."""

import hashlib
import json
import logging
import time

from agents.evolution.architecture_engine import generate_architecture_recommendations
from agents.evolution.config import EvolutionSettings
from agents.evolution.database import EvolutionDatabase
from agents.evolution.feature_engine import generate_feature_recommendations
from agents.evolution.memory import append_evolution_memory
from agents.evolution.prompt import render_evolution_prompt
from agents.evolution.schema import (
    EvolutionExecutionLog,
    EvolutionOutput,
    EvolutionRequest,
    EvolutionScore,
    InnovationOpportunity,
    ImplementationPriority,
)
from agents.evolution.technology_engine import generate_technology_recommendations
from agents.evolution.validator import validate_output, validate_request
from agents.evolution.version_engine import generate_versions
from agents.evolution.workflow_engine import generate_workflow_recommendations

logger = logging.getLogger(__name__)


class EvolutionServiceError(RuntimeError):
    """Raised when Evolution cannot run."""


class EvolutionService:
    """Runs deterministic product evolution from previous-agent outputs."""

    def __init__(self, settings: EvolutionSettings, database: EvolutionDatabase | None = None) -> None:
        self.settings = settings
        self.database = database

    def run(self, request: EvolutionRequest, request_id: str) -> EvolutionOutput:
        """Validate, evolve, persist, and return Evolution output."""

        start = time.perf_counter()
        warnings: list[str] = []
        validate_request(request, self.settings)
        rendered_prompt = render_evolution_prompt(
            json.dumps(
                {
                    "request_id": request_id,
                    "astra_request_id": request.astra_output.request_id,
                    "discovery_request_id": request.discovery_output.request_id,
                    "gapfinder_request_id": request.gapfinder_output.request_id,
                    "opportunity_count": len(request.gapfinder_output.opportunities),
                },
                sort_keys=True,
            )
        )

        versions = generate_versions(request.astra_output, request.gapfinder_output)
        feature_changes = generate_feature_recommendations(request.astra_output, request.gapfinder_output)
        technology_changes = generate_technology_recommendations(request.astra_output, request.gapfinder_output)
        architecture_changes = generate_architecture_recommendations(request.astra_output, request.gapfinder_output)
        workflow_changes = generate_workflow_recommendations(request.astra_output, request.gapfinder_output)
        innovation_opportunities = self._innovation_opportunities(request)
        priorities = self._collect_priorities(versions, feature_changes, technology_changes, architecture_changes, workflow_changes, innovation_opportunities)
        score = self._score(request, feature_changes, technology_changes, architecture_changes, workflow_changes, innovation_opportunities)
        warnings.extend(self._faiss_warnings())

        self._persist(request_id, versions, feature_changes, technology_changes, architecture_changes)
        execution_time_ms = round((time.perf_counter() - start) * 1000, 2)
        output = EvolutionOutput(
            request_id=request_id,
            astra_request_id=request.astra_output.request_id,
            discovery_request_id=request.discovery_output.request_id,
            gapfinder_request_id=request.gapfinder_output.request_id,
            evolution_versions=versions,
            feature_changes=feature_changes,
            technology_changes=technology_changes,
            architecture_changes=architecture_changes,
            workflow_changes=workflow_changes,
            innovation_opportunities=innovation_opportunities,
            implementation_priority=priorities,
            evolution_score=score,
            confidence=self._confidence(request),
            shared_memory={},
            execution_log=EvolutionExecutionLog(
                execution_time_ms=execution_time_ms,
                versions_generated=len(versions),
                recommendations=len(feature_changes) + len(technology_changes) + len(architecture_changes) + len(workflow_changes) + len(innovation_opportunities),
                architecture_changes=len(architecture_changes),
                feature_changes=len(feature_changes),
                warnings=warnings,
                errors=[],
            ),
            warnings=warnings,
        )
        base_memory = request.gapfinder_output.shared_memory or request.astra_output.shared_memory.model_dump(mode="json")
        output.shared_memory = append_evolution_memory(base_memory, output)
        output.shared_memory["evolution"]["prompt_fingerprint"] = hashlib.sha256(rendered_prompt.encode("utf-8")).hexdigest()
        self._parse_with_langchain(output)
        validate_output(output)
        return output

    def _innovation_opportunities(self, request: EvolutionRequest) -> list[InnovationOpportunity]:
        opportunities: list[InnovationOpportunity] = []
        types = ["Unique Feature", "Advanced Feature", "Future Feature", "Research Feature", "Patent Opportunity"]
        for index, opportunity in enumerate(request.gapfinder_output.opportunities[:5]):
            opportunity_type = types[index % len(types)]
            gaps = opportunity.gaps
            gap_title = gaps[0].title if gaps else opportunity.statement
            priority = "Build Now" if opportunity.priority.level == "High" else "Build Later"
            if opportunity_type in {"Future Feature", "Research Feature", "Patent Opportunity"}:
                priority = "Future Research"
            opportunities.append(
                InnovationOpportunity(
                    title=f"{opportunity_type}: {gap_title}",
                    description=opportunity.statement,
                    opportunity_type=opportunity_type,
                    business_value="Creates a stronger market position by addressing a ranked opportunity from GapFinder.",
                    technical_value="Focuses engineering effort on evidence-backed differentiation rather than speculative scope.",
                    innovation_value="Transforms a detected gap into a traceable product capability.",
                    implementation_difficulty="High" if opportunity.score.technology_gap >= 80 else "Medium",
                    priority=ImplementationPriority(level=priority, rationale=f"Based on GapFinder score {opportunity.score.score}."),
                    supporting_gap_ids=[opportunity.claim_id],
                    supporting_evidence_ids=opportunity.supporting_evidence_ids,
                )
            )
        return opportunities

    def _score(self, request: EvolutionRequest, feature_changes, technology_changes, architecture_changes, workflow_changes, innovation_opportunities) -> EvolutionScore:
        opportunity_average = sum(item.score.score for item in request.gapfinder_output.opportunities) / len(request.gapfinder_output.opportunities)
        innovation = min(100, round(opportunity_average + len(innovation_opportunities) * 4))
        technical = min(100, 45 + len(technology_changes) * 10 + len(architecture_changes) * 8)
        business = min(100, 45 + len([item for item in feature_changes if item.priority.level == "Build Now"]) * 8)
        scalability = min(100, 45 + len(workflow_changes) * 12 + len(architecture_changes) * 12)
        user_value = min(100, 45 + len(request.astra_output.shared_memory.users) * 8 + len(feature_changes) * 4)
        score = round(innovation * 0.25 + technical * 0.2 + business * 0.2 + scalability * 0.15 + user_value * 0.2)
        return EvolutionScore(
            score=int(score),
            innovation_improvement=int(innovation),
            technical_improvement=int(technical),
            business_improvement=int(business),
            scalability_improvement=int(scalability),
            user_value=int(user_value),
            explanation=(
                "Weighted from innovation improvement, technical improvement, business improvement, scalability improvement, "
                f"and user value: {innovation}, {technical}, {business}, {scalability}, {user_value}."
            ),
        )

    def _confidence(self, request: EvolutionRequest) -> float:
        evidence_count = sum(len(collection.evidence) for collection in request.discovery_output.collections)
        gapfinder_confidence = request.gapfinder_output.confidence
        return round(max(0.2, min(0.94, gapfinder_confidence * 0.65 + min(evidence_count, 8) * 0.035)), 2)

    def _collect_priorities(self, *groups) -> list[ImplementationPriority]:
        priorities: list[ImplementationPriority] = []
        for group in groups:
            for item in group:
                priorities.append(item.priority)
        return priorities

    def _persist(self, request_id: str, versions, feature_changes, technology_changes, architecture_changes) -> None:
        database = self.database or EvolutionDatabase(self.settings.database_path)
        database.save(request_id, versions, feature_changes, technology_changes, architecture_changes)

    def _faiss_warnings(self) -> list[str]:
        if not self.settings.faiss_index_path.exists():
            return [f"FAISS index not found at {self.settings.faiss_index_path}; Evolution did not generate embeddings."]
        try:
            import faiss

            index = faiss.read_index(str(self.settings.faiss_index_path))
            return [f"Read existing FAISS index with {index.ntotal} vectors; no embeddings generated."]
        except ImportError:
            return ["faiss-cpu is not installed; Evolution continued without vector reads."]
        except Exception as exc:
            return [f"Could not read FAISS index: {exc}."]

    def _parse_with_langchain(self, output: EvolutionOutput) -> None:
        try:
            from langchain_core.output_parsers import JsonOutputParser
        except ImportError as exc:
            raise EvolutionServiceError("Evolution requires langchain-core for output parsing.") from exc
        JsonOutputParser().parse(output.model_dump_json())


def build_evolution_service(settings: EvolutionSettings) -> EvolutionService:
    """Build an Evolution service."""

    return EvolutionService(settings=settings)
