"""Core GapFinder Agent service."""

import hashlib
import json
import logging
import time
from collections import Counter

from agents.gapfinder.analysis import analyze_claims
from agents.gapfinder.config import GapFinderSettings
from agents.gapfinder.database import GapFinderDatabase
from agents.gapfinder.memory import append_gapfinder_memory
from agents.gapfinder.prompt import render_analysis_prompt
from agents.gapfinder.schema import GapFinderExecutionLog, GapFinderOutput, GapFinderRequest
from agents.gapfinder.validator import validate_output, validate_request

logger = logging.getLogger(__name__)


class GapFinderServiceError(RuntimeError):
    """Raised when GapFinder cannot run."""


class GapFinderService:
    """Runs deterministic opportunity intelligence from Discovery outputs."""

    def __init__(self, settings: GapFinderSettings, database: GapFinderDatabase | None = None) -> None:
        self.settings = settings
        self.database = database

    def run(self, request: GapFinderRequest, request_id: str) -> GapFinderOutput:
        """Validate, analyze, persist, and return GapFinder output."""

        warnings: list[str] = []
        start = time.perf_counter()
        validate_request(request, self.settings)
        prompt_context = {
            "request_id": request_id,
            "astra_request_id": request.astra_output.request_id,
            "discovery_request_id": request.discovery_output.request_id,
            "claim_count": len(request.astra_output.shared_memory.claims),
        }
        rendered_prompt = render_analysis_prompt(json.dumps(prompt_context, sort_keys=True))
        analyses = analyze_claims(request.astra_output, request.discovery_output, self.settings)
        warnings.extend(self._faiss_warnings())
        self._persist(request_id, analyses)
        execution_time_ms = round((time.perf_counter() - start) * 1000, 2)
        output = self._build_output(request, request_id, analyses, warnings, execution_time_ms, rendered_prompt)
        self._parse_with_langchain(output)
        validate_output(output)
        return output

    def _build_output(
        self,
        request: GapFinderRequest,
        request_id: str,
        analyses,
        warnings: list[str],
        execution_time_ms: float,
        rendered_prompt: str,
    ) -> GapFinderOutput:
        opportunities = sorted(
            [analysis.opportunity for analysis in analyses],
            key=lambda item: (-item.score.score, item.priority.level, item.claim_id),
        )
        coverage = [analysis.coverage for analysis in analyses]
        all_gaps = [gap for analysis in analyses for gap in analysis.opportunity.gaps]
        coverage_counts = Counter(item.status for item in coverage)
        shared_memory = append_gapfinder_memory(request.astra_output, analyses)
        shared_memory["gapfinder"]["prompt_fingerprint"] = hashlib.sha256(rendered_prompt.encode("utf-8")).hexdigest()
        execution_log = GapFinderExecutionLog(
            execution_time_ms=execution_time_ms,
            claims_processed=len(analyses),
            opportunities_found=len(opportunities),
            coverage=dict(coverage_counts),
            warnings=warnings,
            errors=[],
        )
        confidence = round(sum(item.confidence for item in opportunities) / len(opportunities), 2) if opportunities else 0.0
        return GapFinderOutput(
            request_id=request_id,
            astra_request_id=request.astra_output.request_id,
            discovery_request_id=request.discovery_output.request_id,
            claim_analysis=analyses,
            coverage_analysis=coverage,
            feature_gaps=[gap for gap in all_gaps if gap.gap_type == "feature"],
            technology_gaps=[gap for gap in all_gaps if gap.gap_type == "technology"],
            research_gaps=[gap for gap in all_gaps if gap.gap_type == "research"],
            market_gaps=[gap for gap in all_gaps if gap.gap_type == "market"],
            business_gaps=[gap for gap in all_gaps if gap.gap_type == "business"],
            opportunity_statements=[item.statement for item in opportunities],
            opportunities=opportunities,
            opportunity_scores=[item.score for item in opportunities],
            priorities=[item.priority for item in opportunities],
            confidence=confidence,
            shared_memory=shared_memory,
            execution_log=execution_log,
            warnings=warnings,
        )

    def _persist(self, request_id: str, analyses) -> None:
        database = self.database or GapFinderDatabase(self.settings.database_path)
        database.save(request_id, analyses)

    def _faiss_warnings(self) -> list[str]:
        """Read existing FAISS metadata without mutating the index."""

        if not self.settings.faiss_index_path.exists():
            return [f"FAISS index not found at {self.settings.faiss_index_path}; continuing with Discovery embedding IDs only."]
        try:
            import faiss

            index = faiss.read_index(str(self.settings.faiss_index_path))
            return [f"Read existing FAISS index with {index.ntotal} vectors."]
        except ImportError:
            return ["faiss-cpu is not installed; continuing with Discovery embedding IDs only."]
        except Exception as exc:
            return [f"Could not read FAISS index: {exc}."]

    def _parse_with_langchain(self, output: GapFinderOutput) -> None:
        """Exercise LangChain output parsing over deterministic structured output."""

        try:
            from langchain_core.output_parsers import JsonOutputParser
        except ImportError as exc:
            raise GapFinderServiceError("GapFinder requires langchain-core for output parsing.") from exc
        JsonOutputParser().parse(output.model_dump_json())


def build_gapfinder_service(settings: GapFinderSettings) -> GapFinderService:
    """Build a GapFinder service."""

    return GapFinderService(settings=settings)
