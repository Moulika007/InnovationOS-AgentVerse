"""Workflow evolution recommendations."""

from agents.astra.schema import AgentOutput as AstraOutput
from agents.evolution.schema import ImplementationPriority, WorkflowRecommendation
from agents.gapfinder.schema import GapFinderOutput


def generate_workflow_recommendations(
    astra_output: AstraOutput,
    gapfinder_output: GapFinderOutput,
) -> list[WorkflowRecommendation]:
    """Recommend workflow, automation, and agent communication improvements."""

    top = gapfinder_output.opportunities[0]
    title = astra_output.shared_memory.metadata.project_title
    return [
        WorkflowRecommendation(
            current_workflow=f"{title} currently flows through ASTRA, Discovery, and GapFinder before Evolution.",
            recommended_workflow=(
                "Use a gated pipeline: validate ASTRA claims, verify Discovery evidence, rank GapFinder opportunities, "
                "then evolve features only when evidence IDs and gap IDs are present."
            ),
            automation_value="Prevents unsupported feature expansion and makes repeated evolution runs deterministic.",
            agent_communication_value="Downstream agents receive structured versions, recommendations, priorities, and evidence references.",
            priority=ImplementationPriority(level="Build Now", rationale="The workflow enforces the no-random-feature rule."),
            supporting_evidence_ids=top.supporting_evidence_ids,
        )
    ]
