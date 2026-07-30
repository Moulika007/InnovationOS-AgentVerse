"""Core Strategy Agent service."""

import hashlib
import json
import logging
import time

from agents.strategy.architecture_engine import generate_architecture_plan
from agents.strategy.config import StrategySettings
from agents.strategy.cost_engine import generate_cost_estimates
from agents.strategy.database import StrategyDatabase
from agents.strategy.deployment_engine import generate_deployment_plan, generate_infrastructure_plan, generate_scalability_plan
from agents.strategy.memory import append_strategy_memory
from agents.strategy.prompt import render_strategy_prompt
from agents.strategy.roadmap_engine import generate_development_tasks, generate_roadmap
from agents.strategy.schema import StrategyExecutionLog, StrategyOutput, StrategyRequest
from agents.strategy.team_engine import generate_success_metrics, generate_team_plan
from agents.strategy.technology_engine import generate_technology_recommendations
from agents.strategy.validator import validate_output, validate_request

logger = logging.getLogger(__name__)


class StrategyServiceError(RuntimeError):
    """Raised when Strategy cannot run."""


class StrategyService:
    """Creates CTO-level implementation strategy from previous-agent outputs."""

    def __init__(self, settings: StrategySettings, database: StrategyDatabase | None = None) -> None:
        self.settings = settings
        self.database = database

    def run(self, request: StrategyRequest, request_id: str) -> StrategyOutput:
        """Validate, plan, persist, and return Strategy output."""

        start = time.perf_counter()
        warnings: list[str] = []
        validate_request(request, self.settings)
        rendered_prompt = render_strategy_prompt(
            json.dumps(
                {
                    "request_id": request_id,
                    "astra": request.astra_output.request_id,
                    "discovery": request.discovery_output.request_id,
                    "gapfinder": request.gapfinder_output.request_id,
                    "evolution": request.evolution_output.request_id,
                    "critic": request.critic_output.request_id,
                    "opportunities": len(request.gapfinder_output.opportunities),
                    "risks": self._risk_count(request),
                },
                sort_keys=True,
            )
        )
        warnings.extend(self._faiss_warnings())

        architecture = generate_architecture_plan(request)
        technology_stack = generate_technology_recommendations(request)
        roadmap = generate_roadmap(request)
        development_tasks = generate_development_tasks(request)
        infrastructure_plan = generate_infrastructure_plan(request)
        deployment_plan = generate_deployment_plan(request)
        scalability_plan = generate_scalability_plan(request)
        cost_estimate = generate_cost_estimates(request)
        team_plan = generate_team_plan(request)
        kpis = generate_success_metrics(request)

        self._persist(request_id, architecture, roadmap, development_tasks, deployment_plan, team_plan)
        execution_time_ms = round((time.perf_counter() - start) * 1000, 2)
        output = StrategyOutput(
            request_id=request_id,
            astra_request_id=request.astra_output.request_id,
            discovery_request_id=request.discovery_output.request_id,
            gapfinder_request_id=request.gapfinder_output.request_id,
            evolution_request_id=request.evolution_output.request_id,
            critic_request_id=request.critic_output.request_id,
            architecture=architecture,
            technology_stack=technology_stack,
            roadmap=roadmap,
            development_tasks=development_tasks,
            infrastructure_plan=infrastructure_plan,
            deployment_plan=deployment_plan,
            scalability_plan=scalability_plan,
            cost_estimate=cost_estimate,
            team_plan=team_plan,
            kpis=kpis,
            confidence=self._confidence(request),
            shared_memory={},
            execution_log=StrategyExecutionLog(
                execution_time_ms=execution_time_ms,
                architecture_generated=True,
                roadmap_generated=True,
                tasks_generated=len(development_tasks),
                warnings=warnings,
                errors=[],
            ),
            warnings=warnings,
        )
        output.shared_memory = append_strategy_memory(request.critic_output.shared_memory, output)
        output.shared_memory["strategy"]["prompt_fingerprint"] = hashlib.sha256(rendered_prompt.encode("utf-8")).hexdigest()
        self._parse_with_langchain(output)
        validate_output(output)
        logger.info(
            "Strategy completed",
            extra={
                "request_id": request_id,
                "execution_time_ms": execution_time_ms,
                "architecture_generated": True,
                "roadmap_generated": True,
                "tasks_generated": len(development_tasks),
                "warnings": warnings,
            },
        )
        return output

    def _persist(self, request_id: str, architecture, roadmap, development_tasks, deployment_plan, team_plan) -> None:
        database = self.database or StrategyDatabase(self.settings.database_path)
        database.save(request_id, architecture, roadmap, development_tasks, deployment_plan, team_plan)

    def _faiss_warnings(self) -> list[str]:
        if not self.settings.faiss_index_path.exists():
            return [f"FAISS index not found at {self.settings.faiss_index_path}; Strategy did not generate or recreate vectors."]
        try:
            import faiss

            index = faiss.read_index(str(self.settings.faiss_index_path))
            return [f"Read existing FAISS index with {index.ntotal} vectors; no embeddings generated."]
        except ImportError:
            return ["faiss-cpu is not installed; Strategy continued without vector reads."]
        except Exception as exc:
            return [f"Could not read FAISS index: {exc}."]

    def _parse_with_langchain(self, output: StrategyOutput) -> None:
        try:
            from langchain_core.output_parsers import JsonOutputParser
        except ImportError as exc:
            raise StrategyServiceError("Strategy requires langchain-core for output parsing.") from exc
        JsonOutputParser().parse(output.model_dump_json())

    def _confidence(self, request: StrategyRequest) -> float:
        readiness = request.critic_output.readiness_scores
        readiness_score = sum(item.score for item in readiness) / len(readiness) / 100 if readiness else 0.55
        base = (
            request.astra_output.shared_memory.confidence
            + request.gapfinder_output.confidence
            + request.evolution_output.confidence
            + request.critic_output.confidence
            + readiness_score
        ) / 5
        risk_penalty = min(self._risk_count(request), 10) * 0.01
        return round(max(0.2, min(0.94, base - risk_penalty + 0.05)), 2)

    def _risk_count(self, request: StrategyRequest) -> int:
        return len(
            request.critic_output.technical_risks
            + request.critic_output.business_risks
            + request.critic_output.security_risks
            + request.critic_output.privacy_risks
            + request.critic_output.architecture_risks
            + request.critic_output.implementation_risks
        )


def build_strategy_service(settings: StrategySettings) -> StrategyService:
    """Build a Strategy service."""

    return StrategyService(settings=settings)

