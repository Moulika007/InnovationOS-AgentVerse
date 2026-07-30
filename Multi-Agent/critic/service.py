"""Core Critic Agent service."""

import hashlib
import json
import logging
import time

from agents.critic.architecture_engine import architecture_risk, review_architecture
from agents.critic.config import CriticSettings
from agents.critic.cost_engine import generate_cost_estimates
from agents.critic.database import CriticDatabase
from agents.critic.memory import append_critic_memory
from agents.critic.mitigation_engine import generate_mitigations
from agents.critic.prompt import render_critic_prompt
from agents.critic.risk_engine import generate_risks
from agents.critic.schema import (
    CriticExecutionLog,
    CriticOutput,
    CriticRequest,
    ReadinessScore,
    Risk,
)
from agents.critic.security_engine import generate_security_issues, security_risks_from_issues
from agents.critic.validator import validate_output, validate_request

logger = logging.getLogger(__name__)


class CriticServiceError(RuntimeError):
    """Raised when Critic cannot run."""


class CriticService:
    """Runs multidisciplinary risk review from previous-agent outputs."""

    def __init__(self, settings: CriticSettings, database: CriticDatabase | None = None) -> None:
        self.settings = settings
        self.database = database

    def run(self, request: CriticRequest, request_id: str) -> CriticOutput:
        """Validate, critique, persist, and return Critic output."""

        start = time.perf_counter()
        warnings: list[str] = []
        validate_request(request, self.settings)
        rendered_prompt = render_critic_prompt(
            json.dumps(
                {
                    "request_id": request_id,
                    "evolution_score": request.evolution_output.evolution_score.score,
                    "opportunities": len(request.gapfinder_output.opportunities),
                    "feature_changes": len(request.evolution_output.feature_changes),
                },
                sort_keys=True,
            )
        )

        risks = generate_risks(request.gapfinder_output, request.evolution_output)
        security_issues = generate_security_issues(request.evolution_output)
        risks.extend(security_risks_from_issues(len(risks) + 1, security_issues))
        architecture_review = review_architecture(request.evolution_output)
        risks.append(architecture_risk(len(risks) + 1, architecture_review))
        patent_risk = self._patent_and_legal_risk(len(risks) + 1, request)
        if patent_risk:
            risks.append(patent_risk)
        readiness = self._readiness_scores(request, risks)
        costs = generate_cost_estimates(request.evolution_output)
        mitigations = generate_mitigations(risks)
        warnings.extend(self._faiss_warnings())
        self._persist(request_id, risks, mitigations, readiness, architecture_review)
        execution_time_ms = round((time.perf_counter() - start) * 1000, 2)
        output = self._build_output(
            request,
            request_id,
            risks,
            security_issues,
            architecture_review,
            costs,
            readiness,
            mitigations,
            warnings,
            execution_time_ms,
            rendered_prompt,
        )
        validate_output(output)
        return output

    def _build_output(
        self,
        request: CriticRequest,
        request_id: str,
        risks: list[Risk],
        security_issues,
        architecture_review,
        costs,
        readiness,
        mitigations,
        warnings,
        execution_time_ms: float,
        rendered_prompt: str,
    ) -> CriticOutput:
        output = CriticOutput(
            request_id=request_id,
            astra_request_id=request.astra_output.request_id,
            discovery_request_id=request.discovery_output.request_id,
            gapfinder_request_id=request.gapfinder_output.request_id,
            evolution_request_id=request.evolution_output.request_id,
            technical_risks=[risk for risk in risks if risk.category in {"Technical", "Scalability", "AI"}],
            business_risks=[risk for risk in risks if risk.category in {"Business", "Patent & Legal"}],
            security_risks=[risk for risk in risks if risk.category == "Security"],
            privacy_risks=[risk for risk in risks if risk.category == "Privacy"],
            architecture_risks=[risk for risk in risks if risk.category == "Architecture"],
            implementation_risks=[risk for risk in risks if risk.category == "Implementation"],
            mitigation_strategies=mitigations,
            security_issues=security_issues,
            architecture_review=architecture_review,
            cost_estimates=costs,
            readiness_scores=readiness,
            confidence=self._confidence(request, risks),
            shared_memory={},
            execution_log=CriticExecutionLog(
                execution_time_ms=execution_time_ms,
                risk_count=len(risks),
                warnings=warnings,
                errors=[],
                architecture_reviews=1,
            ),
            warnings=warnings,
        )
        output.shared_memory = append_critic_memory(request.evolution_output.shared_memory, output)
        output.shared_memory["critic"]["prompt_fingerprint"] = hashlib.sha256(rendered_prompt.encode("utf-8")).hexdigest()
        return output

    def _patent_and_legal_risk(self, risk_index: int, request: CriticRequest) -> Risk | None:
        patent_evidence = [
            item
            for collection in request.discovery_output.collections
            for item in collection.evidence
            if item.source_type == "patents"
        ]
        license_evidence = [
            item
            for collection in request.discovery_output.collections
            for item in collection.evidence
            if item.source_type == "github" and item.metadata.get("license")
        ]
        if not patent_evidence and not license_evidence:
            return None
        ids = [item.embedding_id for item in patent_evidence + license_evidence]
        urls = [str(item.url) for item in patent_evidence + license_evidence]
        return Risk(
            id=f"RSK-{risk_index:03d}",
            category="Patent & Legal",
            title="Possible patent or license overlap requires formal review",
            description="Discovery contains patent or licensed open-source evidence that may overlap with evolved product directions.",
            severity="Medium Risk",
            why="Critic identifies possible legal review needs only; this is not legal advice.",
            affected_components=["Patent review", "Open-source licensing", "Commercialization"],
            supporting_evidence_ids=ids,
            supporting_sources=urls,
            confidence=0.68,
        )

    def _readiness_scores(self, request: CriticRequest, risks: list[Risk]) -> list[ReadinessScore]:
        high_risks = sum(1 for risk in risks if risk.severity in {"High Risk", "Critical"})
        medium_risks = sum(1 for risk in risks if risk.severity == "Medium Risk")
        evidence_count = sum(len(collection.evidence) for collection in request.discovery_output.collections)
        evo_score = request.evolution_output.evolution_score.score
        technical = _clamp(evo_score - high_risks * 7 - medium_risks * 2)
        business = _clamp(55 + request.gapfinder_output.confidence * 25 - high_risks * 4)
        deployment = _clamp(60 - len(request.evolution_output.warnings) * 5 - high_risks * 5)
        research = _clamp(45 + min(evidence_count, 10) * 4 - high_risks * 4)
        return [
            ReadinessScore(dimension="Technical Readiness", score=technical, explanation=f"Evolution score {evo_score} adjusted by {high_risks} high-severity and {medium_risks} medium-severity risks."),
            ReadinessScore(dimension="Business Readiness", score=business, explanation=f"GapFinder confidence {request.gapfinder_output.confidence:.0%} with {high_risks} high-risk deductions from business exposure."),
            ReadinessScore(dimension="Deployment Readiness", score=deployment, explanation=f"Baseline reduced by {len(request.evolution_output.warnings)} evolution warnings and {high_risks} critical risk factors."),
            ReadinessScore(dimension="Research Readiness", score=research, explanation=f"Based on {evidence_count} evidence items collected by Discovery, adjusted for {high_risks} high-risk research gaps."),
        ]

    def _confidence(self, request: CriticRequest, risks: list[Risk]) -> float:
        evidence_count = sum(len(collection.evidence) for collection in request.discovery_output.collections)
        base = (request.gapfinder_output.confidence + request.evolution_output.confidence) / 2
        return round(max(0.2, min(0.94, base * 0.7 + min(evidence_count, 8) * 0.035 + min(len(risks), 8) * 0.015)), 2)

    def _persist(self, request_id: str, risks, mitigations, readiness, architecture_review) -> None:
        database = self.database or CriticDatabase(self.settings.database_path)
        database.save(request_id, risks, mitigations, readiness, architecture_review)

    def _faiss_warnings(self) -> list[str]:
        if not self.settings.faiss_index_path.exists():
            return [f"FAISS index not found at {self.settings.faiss_index_path}; Critic did not generate embeddings."]
        try:
            import faiss

            index = faiss.read_index(str(self.settings.faiss_index_path))
            return [f"Read existing FAISS index with {index.ntotal} vectors; no embeddings generated."]
        except ImportError:
            return ["faiss-cpu is not installed; Critic continued without vector reads."]
        except Exception as exc:
            return [f"Could not read FAISS index: {exc}."]




def _clamp(value: float) -> int:
    return int(round(max(0, min(100, value))))


def build_critic_service(settings: CriticSettings) -> CriticService:
    """Build a Critic service."""

    return CriticService(settings=settings)
