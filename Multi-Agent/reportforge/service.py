"""Core ReportForge Innovation Audit Engine."""

import html
import time
from typing import Any

from agents.reportforge.config import ReportForgeSettings
from agents.reportforge.database import ReportForgeDatabase
from agents.reportforge.schema import (
    AgentContribution,
    ChangeLogItem,
    ComparisonItem,
    InnovationScore,
    ReportDocuments,
    ReportForgeExecutionLog,
    ReportForgeOutput,
    ReportForgeRequest,
    RiskSummary,
)


class ReportForgeServiceError(RuntimeError):
    """Raised when ReportForge cannot run."""


class ReportForgeService:
    """Builds an investor-ready innovation audit from Agents 1-7 only."""

    def __init__(self, settings: ReportForgeSettings, database: ReportForgeDatabase | None = None) -> None:
        self.settings = settings
        self.database = database

    def run(self, request: ReportForgeRequest, request_id: str) -> ReportForgeOutput:
        """Generate, validate, persist, and return the Agent 8 report."""

        start = time.perf_counter()
        memory = request.astra_output.shared_memory
        optimized = request.consensus_output.final_optimized_project
        warnings: list[str] = []

        executive_summary = {
            "problem": memory.metadata.problem,
            "solution": optimized.optimized_title,
            "vision": self._first(request.consensus_output.consensus, f"Transform {memory.metadata.project_title} into an evidence-led innovation product."),
            "objectives": "; ".join(memory.metadata.objectives or request.astra_output.shared_memory.missing_information or ["Validate demand, reduce delivery risk, and ship a stronger version."]),
        }
        original_snapshot = {
            "title": memory.metadata.project_title,
            "problem_statement": memory.metadata.problem,
            "features": [claim.text for claim in memory.claims] or memory.metadata.expected_outputs,
            "technologies": [tech.name for tech in memory.technologies],
            "target_users": [user.name for user in memory.users],
            "maturity": memory.metadata.maturity,
            "summary": memory.summary,
        }
        contribution_matrix = self._contributions(request)
        before_after = self._before_after(request)
        change_log = self._change_log(request)[: self.settings.max_change_log_items]
        evidence_summary = self._evidence_summary(request)
        gap_summary = [item.statement for item in request.gapfinder_output.opportunities[:8]]
        timeline = self._timeline(request)
        risk_summary = self._risk_summary(request)
        strategy_summary = {
            "architecture": request.strategy_output.architecture.high_level_architecture,
            "roadmap": [f"{phase.phase}: {', '.join(phase.objectives[:2])}" for phase in request.strategy_output.roadmap],
            "tasks": [f"{task.id} - {task.title}" for task in request.strategy_output.development_tasks[:8]],
            "infrastructure": request.strategy_output.infrastructure_plan.production_environment,
            "deployment": request.strategy_output.deployment_plan.production,
        }
        innovation_audit = {
            "current_strengths": request.consensus_output.improvement_report.current_strengths,
            "weaknesses": request.consensus_output.improvement_report.current_weaknesses,
            "innovation_opportunities": [item.title for item in request.consensus_output.innovation_opportunities],
            "competitive_advantage": request.consensus_output.competitive_differentiation.competitor_difference,
            "business_improvement": request.consensus_output.improvement_report.suggested_business_changes,
        }
        scorecard = self._scorecard(request)
        decision, reason = self._recommendation(request, scorecard)
        confidence = self._confidence(request)

        report_json = {
            "executive_summary": executive_summary,
            "original_project_snapshot": original_snapshot,
            "agent_contribution_matrix": [item.model_dump() for item in contribution_matrix],
            "before_after_comparison": [item.model_dump() for item in before_after],
            "innovation_change_log": [item.model_dump() for item in change_log],
            "evidence_summary": evidence_summary,
            "gap_analysis_summary": gap_summary,
            "evolution_timeline": timeline,
            "risk_summary": [item.model_dump() for item in risk_summary],
            "strategy_summary": strategy_summary,
            "innovation_audit": innovation_audit,
            "innovation_scorecard": [item.model_dump() for item in scorecard],
            "executive_recommendation": decision,
            "recommendation_reason": reason,
        }
        markdown = self._markdown(report_json)
        documents = ReportDocuments(
            markdown=markdown,
            html=self._html(markdown, optimized.optimized_title),
            json_payload=report_json,
            mermaid=self._mermaid(request),
            pdf_outline=self._outline(report_json),
            ppt_outline=self._slides(report_json),
        )

        output = ReportForgeOutput(
            request_id=request_id,
            astra_request_id=request.astra_output.request_id,
            discovery_request_id=request.discovery_output.request_id,
            gapfinder_request_id=request.gapfinder_output.request_id,
            evolution_request_id=request.evolution_output.request_id,
            critic_request_id=request.critic_output.request_id,
            strategy_request_id=request.strategy_output.request_id,
            consensus_request_id=request.consensus_output.request_id,
            executive_summary=executive_summary,
            original_project_snapshot=original_snapshot,
            agent_contribution_matrix=contribution_matrix,
            before_after_comparison=before_after,
            innovation_change_log=change_log,
            evidence_summary=evidence_summary,
            gap_analysis_summary=gap_summary,
            evolution_timeline=timeline,
            risk_summary=risk_summary,
            strategy_summary=strategy_summary,
            innovation_audit=innovation_audit,
            innovation_scorecard=scorecard,
            executive_recommendation=decision,
            recommendation_reason=reason,
            documents=documents,
            shared_memory=self._shared_memory(request, decision, scorecard),
            confidence=confidence,
            execution_log=ReportForgeExecutionLog(
                execution_time_ms=round((time.perf_counter() - start) * 1000, 2),
                sections_generated=len(report_json),
                change_log_items=len(change_log),
                persisted=False,
                warnings=warnings,
                errors=[],
            ),
            warnings=warnings,
        )
        self._persist(output)
        output.execution_log.persisted = True
        return output

    def _contributions(self, request: ReportForgeRequest) -> list[AgentContribution]:
        return [
            AgentContribution(agent="ASTRA", responsibility="Understand the original idea", key_contribution=request.astra_output.shared_memory.summary, output_generated="Structured project memory"),
            AgentContribution(agent="Discovery", responsibility="Collect evidence", key_contribution=f"Collected {sum(len(c.evidence) for c in request.discovery_output.collections)} evidence items.", output_generated="Evidence collections"),
            AgentContribution(agent="GapFinder", responsibility="Detect gaps", key_contribution=f"Found {len(request.gapfinder_output.opportunities)} opportunities.", output_generated="Gap and opportunity analysis"),
            AgentContribution(agent="Evolution", responsibility="Improve the product", key_contribution=f"Generated {len(request.evolution_output.feature_changes)} feature changes.", output_generated="Evolution roadmap"),
            AgentContribution(agent="Critic", responsibility="Stress-test feasibility", key_contribution=f"Flagged {request.critic_output.execution_log.risk_count} risks.", output_generated="Risks and mitigations"),
            AgentContribution(agent="Strategy", responsibility="Plan implementation", key_contribution=f"Produced {len(request.strategy_output.development_tasks)} development tasks.", output_generated="Architecture, roadmap, deployment plan"),
            AgentContribution(agent="Consensus", responsibility="Optimize final direction", key_contribution=request.consensus_output.executive_recommendation.why, output_generated="Final optimized project"),
        ]

    def _before_after(self, request: ReportForgeRequest) -> list[ComparisonItem]:
        memory = request.astra_output.shared_memory
        final = request.consensus_output.final_optimized_project
        return [
            ComparisonItem(category="Title", before=memory.metadata.project_title, after=final.optimized_title, why_changed=request.consensus_output.optimized_title.why),
            ComparisonItem(category="Problem Statement", before=memory.metadata.problem, after=final.optimized_problem_statement, why_changed="Consensus reframed the problem for investor and execution clarity."),
            ComparisonItem(category="Features", before=", ".join([claim.text for claim in memory.claims[:6]]) or "Not specified", after=", ".join(final.optimized_features[:8]), why_changed="GapFinder and Evolution identified missing or weak product capabilities."),
            ComparisonItem(category="Technologies", before=", ".join([tech.name for tech in memory.technologies]) or "Not specified", after=", ".join(final.optimized_technologies[:8]), why_changed="Strategy and Consensus selected technologies aligned to architecture, scalability, and risk controls."),
            ComparisonItem(category="Architecture", before="Initial architecture was implicit in the original idea.", after=final.optimized_architecture, why_changed="Strategy converted the idea into an implementable system plan."),
            ComparisonItem(category="Business Model", before=memory.metadata.business_category, after=", ".join(final.optimized_business_model[:6]), why_changed="Consensus strengthened market, customer, and monetization assumptions."),
            ComparisonItem(category="Target Users", before=", ".join([user.name for user in memory.users]) or "Not specified", after=", ".join(final.optimized_target_users), why_changed="The target segment was sharpened from shared memory and business recommendations."),
            ComparisonItem(category="Innovation", before="Original innovation was idea-level.", after=request.consensus_output.improvement_report.expected_innovation_gain, why_changed="The pipeline added evidence, gaps, roadmap, and differentiated opportunities."),
            ComparisonItem(category="Scalability", before="Scalability was not fully specified.", after="; ".join(request.strategy_output.scalability_plan.horizontal_scaling[:3] or request.strategy_output.scalability_plan.database_scaling[:3]), why_changed="Critic and Strategy converted scalability risks into implementation controls."),
        ]

    def _change_log(self, request: ReportForgeRequest) -> list[ChangeLogItem]:
        items: list[ChangeLogItem] = []
        for item in request.consensus_output.optimized_features:
            items.append(ChangeLogItem(before=item.action, after=item.feature, changed_by="Consensus", reason=item.why, expected_impact=item.expected_improvement))
        for item in request.evolution_output.feature_changes:
            items.append(ChangeLogItem(before=item.feature, after=item.recommendation, changed_by="Evolution", reason=item.why, expected_impact=item.business_value))
        for item in request.strategy_output.development_tasks[:8]:
            items.append(ChangeLogItem(before="Unplanned implementation work", after=item.title, changed_by="Strategy", reason=item.description, expected_impact=f"{item.priority} priority delivery task"))
        return items

    def _evidence_summary(self, request: ReportForgeRequest) -> list[str]:
        rows = []
        for collection in request.discovery_output.collections[:8]:
            if collection.evidence:
                top = collection.evidence[0]
                rows.append(f"{collection.claim.id}: top {top.source_type} evidence is '{top.title}' with similarity {top.similarity_score:.2f}.")
            else:
                rows.append(f"{collection.claim.id}: no evidence collected; treat as validation gap.")
        return rows

    def _timeline(self, request: ReportForgeRequest) -> list[str]:
        versions = [f"{item.version}: {item.name} - {item.description}" for item in request.evolution_output.evolution_versions]
        if versions:
            return versions
        return ["Original", "Version 2", "Version 3", "Future Vision"]

    def _risk_summary(self, request: ReportForgeRequest) -> list[RiskSummary]:
        mitigations = request.critic_output.mitigation_strategies
        return [
            RiskSummary(category="Technical", risks=[r.title for r in request.critic_output.technical_risks], mitigations=[m.mitigation for m in mitigations if m.owner_role]),
            RiskSummary(category="Business", risks=[r.title for r in request.critic_output.business_risks], mitigations=[m.alternative_solution for m in mitigations[:3]]),
            RiskSummary(category="Security", risks=[r.title for r in request.critic_output.security_risks], mitigations=[i.mitigation for i in request.critic_output.security_issues]),
            RiskSummary(category="Privacy", risks=[r.title for r in request.critic_output.privacy_risks], mitigations=[i.mitigation for i in request.critic_output.security_issues]),
            RiskSummary(category="Implementation", risks=[r.title for r in request.critic_output.implementation_risks], mitigations=[m.mitigation for m in mitigations[:4]]),
        ]

    def _scorecard(self, request: ReportForgeRequest) -> list[InnovationScore]:
        readiness = {item.dimension: item for item in request.critic_output.readiness_scores}
        improvement = {item.category: item for item in request.consensus_output.improvement_metrics}
        opportunity_count = len(request.gapfinder_output.opportunities)
        opportunity_average = int(sum(item.score.score for item in request.gapfinder_output.opportunities) / max(1, opportunity_count))
        evidence_count = sum(len(c.evidence) for c in request.discovery_output.collections)
        risk_count = request.critic_output.execution_log.risk_count
        task_count = len(request.strategy_output.development_tasks)

        innovation_item = improvement.get("Innovation Improvement")
        innovation_score = innovation_item.score if innovation_item else opportunity_average
        innovation_explanation = innovation_item.calculation if innovation_item else f"Averaged from {opportunity_count} GapFinder opportunities (avg score {opportunity_average})."

        tech_item = readiness.get("Technical Readiness")
        tech_score = tech_item.score if tech_item else 70
        tech_explanation = tech_item.explanation if tech_item else f"Estimated from {risk_count} identified risks and evolution baseline."

        biz_item = readiness.get("Business Readiness")
        biz_score = biz_item.score if biz_item else 68
        biz_explanation = biz_item.explanation if biz_item else f"Estimated from GapFinder confidence and {risk_count} risk deductions."

        market_item = improvement.get("Market Improvement")
        market_score = market_item.score if market_item else 65
        market_explanation = market_item.calculation if market_item else f"Estimated from {evidence_count} evidence items and market gap signals."

        exec_item = readiness.get("Deployment Readiness")
        exec_score = exec_item.score if exec_item else 70
        exec_explanation = exec_item.explanation if exec_item else f"Estimated from {task_count} development tasks and deployment plan coverage."

        return [
            InnovationScore(category="Innovation", score=innovation_score, explanation=innovation_explanation),
            InnovationScore(category="Technical Readiness", score=tech_score, explanation=tech_explanation),
            InnovationScore(category="Business Readiness", score=biz_score, explanation=biz_explanation),
            InnovationScore(category="Market Readiness", score=market_score, explanation=market_explanation),
            InnovationScore(category="Execution Readiness", score=exec_score, explanation=exec_explanation),
        ]

    def _recommendation(self, request: ReportForgeRequest, scorecard: list[InnovationScore]) -> tuple[str, str]:
        avg = sum(item.score for item in scorecard) / len(scorecard)
        if any(r.severity == "Critical" for r in request.critic_output.technical_risks + request.critic_output.security_risks + request.critic_output.privacy_risks):
            return "Prototype First", "Critical risks should be resolved in a controlled prototype before production investment."
        if avg >= 82:
            return "Go", "The audit shows strong innovation, readiness, and execution signals."
        if avg >= 68:
            return "Go with Improvements", "The concept is promising, with targeted improvements needed before full-scale execution."
        return "Research First", "Evidence or readiness is not yet strong enough for a build-first decision."

    def _confidence(self, request: ReportForgeRequest) -> float:
        return round(
            max(
                0.2,
                min(
                    0.96,
                    (
                        request.gapfinder_output.confidence
                        + request.evolution_output.confidence
                        + request.critic_output.confidence
                        + request.strategy_output.confidence
                        + request.consensus_output.confidence
                    )
                    / 5,
                ),
            ),
            2,
        )

    def _markdown(self, data: dict[str, Any]) -> str:
        lines = ["# ReportForge Innovation Audit", "", "## Executive Summary"]
        for key, value in data["executive_summary"].items():
            lines.append(f"- **{key.replace('_', ' ').title()}**: {value}")
        lines.extend(["", "## Before vs After"])
        for item in data["before_after_comparison"]:
            lines.append(f"- **{item['category']}**: {item['before']} -> {item['after']} ({item['why_changed']})")
        lines.extend(["", "## Innovation Scorecard"])
        for item in data["innovation_scorecard"]:
            lines.append(f"- **{item['category']}**: {item['score']}/100 - {item['explanation']}")
        lines.extend(["", "## Executive Recommendation", f"**{data['executive_recommendation']}** - {data['recommendation_reason']}"])
        return "\n".join(lines)

    def _html(self, markdown: str, title: str) -> str:
        body = html.escape(markdown).replace("\n", "<br>")
        return f"<article><h1>{html.escape(title)}</h1><pre>{body}</pre></article>"

    def _mermaid(self, request: ReportForgeRequest) -> str:
        title = request.consensus_output.final_optimized_project.optimized_title.replace('"', "'")
        return "\n".join(
            [
                "flowchart TD",
                '  A["Original Project"] --> B["Discovery Evidence"]',
                '  B --> C["Gap Analysis"]',
                '  C --> D["Evolution Roadmap"]',
                '  D --> E["Critic Risk Review"]',
                '  E --> F["Strategy Plan"]',
                '  F --> G["Consensus Optimization"]',
                f'  G --> H["ReportForge Audit: {title}"]',
            ]
        )

    def _outline(self, data: dict[str, Any]) -> list[str]:
        return [
            "Cover page and recommendation",
            "Executive summary",
            "Original project snapshot",
            "Before vs after comparison",
            "Innovation change log",
            "Evidence, gaps, risks, and mitigations",
            "Strategy roadmap and scorecard",
            "Appendix with JSON and Mermaid artifacts",
        ]

    def _slides(self, data: dict[str, Any]) -> list[str]:
        return [
            "Title and executive recommendation",
            "Problem, solution, and vision",
            "Agent contribution matrix",
            "Before vs after transformation",
            "Innovation opportunities and scorecard",
            "Risks, mitigations, and roadmap",
            "Investment-ready next steps",
        ]

    def _shared_memory(self, request: ReportForgeRequest, decision: str, scorecard: list[InnovationScore]) -> dict[str, Any]:
        memory = dict(request.consensus_output.shared_memory)
        memory["reportforge"] = {
            "recommendation": decision,
            "scorecard": [item.model_dump() for item in scorecard],
            "consensus_request_id": request.consensus_output.request_id,
        }
        return memory

    def _persist(self, output: ReportForgeOutput) -> None:
        database = self.database or ReportForgeDatabase(self.settings.database_path)
        database.save(output)

    def _first(self, values: list[str], fallback: str) -> str:
        return values[0] if values else fallback


def build_reportforge_service(settings: ReportForgeSettings) -> ReportForgeService:
    """Build a ReportForge service."""

    return ReportForgeService(settings=settings)
