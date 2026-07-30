"""Core Consensus & Innovation Advisor service."""

import hashlib
import json
import logging
import time

from agents.consensus.architecture_optimizer import optimize_architecture, optimize_technologies
from agents.consensus.business_optimizer import optimize_business_model
from agents.consensus.config import ConsensusSettings
from agents.consensus.consensus_engine import collect_opinions, final_consensus, find_agreements, find_conflicts, resolve_conflicts
from agents.consensus.database import ConsensusDatabase
from agents.consensus.feature_optimizer import optimize_features
from agents.consensus.innovation_engine import (
    competitive_differentiation,
    final_optimized_project,
    generate_improvement_metrics,
    generate_innovation_opportunities,
    improvement_report,
    optimize_problem_statement,
)
from agents.consensus.keyword_optimizer import optimize_keywords
from agents.consensus.memory import append_consensus_memory
from agents.consensus.prompt import render_consensus_prompt
from agents.consensus.roadmap_optimizer import optimize_roadmap
from agents.consensus.schema import ConsensusExecutionLog, ConsensusOutput, ConsensusRequest, ExecutiveRecommendation
from agents.consensus.title_optimizer import optimize_title
from agents.consensus.validator import validate_output, validate_request

logger = logging.getLogger(__name__)


class ConsensusServiceError(RuntimeError):
    """Raised when Consensus cannot run."""


class ConsensusService:
    """Runs executive consensus and innovation optimization from prior outputs."""

    def __init__(self, settings: ConsensusSettings, database: ConsensusDatabase | None = None) -> None:
        self.settings = settings
        self.database = database

    def run(self, request: ConsensusRequest, request_id: str) -> ConsensusOutput:
        """Validate, optimize, persist, and return Consensus output."""

        start = time.perf_counter()
        warnings: list[str] = []
        validate_request(request, self.settings)
        rendered_prompt = render_consensus_prompt(
            json.dumps(
                {
                    "request_id": request_id,
                    "astra": request.astra_output.request_id,
                    "discovery": request.discovery_output.request_id,
                    "gapfinder": request.gapfinder_output.request_id,
                    "evolution": request.evolution_output.request_id,
                    "critic": request.critic_output.request_id,
                    "strategy": request.strategy_output.request_id,
                },
                sort_keys=True,
            )
        )
        warnings.extend(self._faiss_warnings())

        opinions = collect_opinions(request)
        agreements = find_agreements(request)
        conflicts = find_conflicts(request)
        resolutions = resolve_conflicts(conflicts)
        consensus = final_consensus(request, resolutions)
        optimized_title = optimize_title(request)
        optimized_keywords = optimize_keywords(request)
        optimized_problem = optimize_problem_statement(request)
        optimized_features = optimize_features(request)
        optimized_technologies = optimize_technologies(request)
        optimized_architecture = optimize_architecture(request)
        optimized_business = optimize_business_model(request)
        optimized_roadmap = optimize_roadmap(request)
        opportunities = generate_innovation_opportunities(request)
        differentiation = competitive_differentiation(request)
        report = improvement_report(request, opportunities)
        metrics = generate_improvement_metrics(request, opportunities)
        final_project = final_optimized_project(
            request,
            optimized_title.selected_title,
            optimized_problem.investor_friendly,
            [item.feature for item in optimized_features],
            [item.recommendation for item in optimized_technologies[:8]],
            [item.stage for item in optimized_roadmap],
        )
        executive_recommendation = self._executive_recommendation(request, metrics)

        execution_time_ms = round((time.perf_counter() - start) * 1000, 2)
        output = ConsensusOutput(
            request_id=request_id,
            astra_request_id=request.astra_output.request_id,
            discovery_request_id=request.discovery_output.request_id,
            gapfinder_request_id=request.gapfinder_output.request_id,
            evolution_request_id=request.evolution_output.request_id,
            critic_request_id=request.critic_output.request_id,
            strategy_request_id=request.strategy_output.request_id,
            opinion_matrix=opinions,
            agreement_matrix=agreements,
            conflict_matrix=conflicts,
            conflict_resolutions=resolutions,
            consensus=consensus,
            optimized_title=optimized_title,
            optimized_keywords=optimized_keywords,
            optimized_problem_statement=optimized_problem,
            optimized_features=optimized_features,
            optimized_technologies=optimized_technologies,
            optimized_architecture=optimized_architecture,
            optimized_business_model=optimized_business,
            optimized_roadmap=optimized_roadmap,
            innovation_opportunities=opportunities,
            competitive_differentiation=differentiation,
            improvement_report=report,
            final_optimized_project=final_project,
            improvement_metrics=metrics,
            executive_recommendation=executive_recommendation,
            confidence=self._confidence(request, metrics),
            shared_memory={},
            execution_log=ConsensusExecutionLog(
                execution_time_ms=execution_time_ms,
                agreements=len(agreements),
                conflicts=len(conflicts),
                optimizations=len(optimized_features) + len(optimized_keywords) + len(optimized_technologies),
                recommendations=len(opportunities) + len(optimized_business),
                warnings=warnings,
                errors=[],
            ),
            warnings=warnings,
        )
        output.shared_memory = append_consensus_memory(request.strategy_output.shared_memory, output)
        output.shared_memory["consensus"]["prompt_fingerprint"] = hashlib.sha256(rendered_prompt.encode("utf-8")).hexdigest()
        self._parse_with_langchain(output)
        validate_output(output)
        self._persist(request_id, output)
        logger.info(
            "Consensus completed",
            extra={
                "request_id": request_id,
                "execution_time_ms": execution_time_ms,
                "agreements": len(agreements),
                "conflicts": len(conflicts),
                "optimizations": output.execution_log.optimizations,
                "recommendations": output.execution_log.recommendations,
                "warnings": warnings,
            },
        )
        return output

    def _persist(self, request_id: str, output: ConsensusOutput) -> None:
        database = self.database or ConsensusDatabase(self.settings.database_path)
        database.save(request_id, output, output.innovation_opportunities, output.final_optimized_project, output.improvement_metrics)

    def _faiss_warnings(self) -> list[str]:
        if not self.settings.faiss_index_path.exists():
            return [f"FAISS index not found at {self.settings.faiss_index_path}; Consensus did not generate or recreate vectors."]
        try:
            import faiss

            index = faiss.read_index(str(self.settings.faiss_index_path))
            return [f"Read existing FAISS index with {index.ntotal} vectors; no embeddings generated."]
        except ImportError:
            return ["faiss-cpu is not installed; Consensus continued without vector reads."]
        except Exception as exc:
            return [f"Could not read FAISS index: {exc}."]

    def _parse_with_langchain(self, output: ConsensusOutput) -> None:
        try:
            from langchain_core.output_parsers import JsonOutputParser
        except ImportError as exc:
            raise ConsensusServiceError("Consensus requires langchain-core for output parsing.") from exc
        JsonOutputParser().parse(output.model_dump_json())

    def _executive_recommendation(self, request: ConsensusRequest, metrics) -> ExecutiveRecommendation:
        average_metric = sum(item.score for item in metrics) / len(metrics)
        critical_risks = [
            risk
            for risk in (
                request.critic_output.technical_risks
                + request.critic_output.security_risks
                + request.critic_output.privacy_risks
                + request.critic_output.architecture_risks
            )
            if risk.severity == "Critical"
        ]
        if critical_risks:
            decision = "Prototype First"
            why = "Critical risks make production premature, but prior outputs still support prototype learning."
        elif average_metric >= 78:
            decision = "Go with Improvements"
            why = "Improvement metrics and prior-agent agreement support continuation with phased upgrades."
        elif average_metric >= 62:
            decision = "Prototype First"
            why = "The project has promise, but should validate value and risk controls before broad launch."
        else:
            decision = "Research More"
            why = "Current improvement metrics do not justify full execution without more validation."
        return ExecutiveRecommendation(
            decision=decision,
            why=why,
            required_conditions=["Maintain evidence traceability", "Close high-priority Critic mitigations", "Validate optimized business model with target users"],
            supporting_references=["Critic.mitigation_strategies", "Strategy.roadmap", "Consensus.improvement_metrics"],
        )

    def _confidence(self, request: ConsensusRequest, metrics) -> float:
        metric_confidence = sum(item.score for item in metrics) / len(metrics) / 100
        base = (
            request.gapfinder_output.confidence
            + request.evolution_output.confidence
            + request.critic_output.confidence
            + request.strategy_output.confidence
            + metric_confidence
        ) / 5
        return round(max(0.2, min(0.95, base)), 2)


def build_consensus_service(settings: ConsensusSettings) -> ConsensusService:
    """Build a Consensus service."""

    return ConsensusService(settings=settings)

