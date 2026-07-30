"""Feature evolution recommendations."""

from agents.astra.schema import AgentOutput as AstraOutput
from agents.evolution.schema import FeatureRecommendation, ImplementationPriority
from agents.gapfinder.schema import GapFinderOutput, Opportunity


def generate_feature_recommendations(
    astra_output: AstraOutput,
    gapfinder_output: GapFinderOutput,
) -> list[FeatureRecommendation]:
    """Generate deterministic feature changes from ASTRA claims and GapFinder gaps."""

    recommendations: list[FeatureRecommendation] = []
    opportunities_by_claim = {opportunity.claim_id: opportunity for opportunity in gapfinder_output.opportunities}
    for claim in astra_output.shared_memory.claims:
        opportunity = opportunities_by_claim.get(claim.id) or gapfinder_output.opportunities[0]
        action = _action_for_opportunity(opportunity)
        gap_title = opportunity.gaps[0].title if opportunity.gaps else opportunity.statement
        recommendations.append(
            FeatureRecommendation(
                feature=claim.text,
                action=action,
                recommendation=_recommendation_text(claim.text, action, opportunity),
                why=opportunity.statement,
                gap_solved=gap_title,
                business_value=f"Addresses '{gap_title}' (score {opportunity.score.score}) to strengthen market positioning against {len(opportunity.gaps)} identified gaps.",
                technical_value=f"Focuses implementation on evidence-backed gap '{gap_title}' with {len(opportunity.supporting_evidence_ids)} supporting evidence items.",
                innovation_value=f"Differentiates '{claim.text}' by solving {opportunity.score.coverage}% coverage gap and {opportunity.score.technology_gap}% technology gap.",
                implementation_difficulty=_difficulty(opportunity),
                priority=ImplementationPriority(
                    level=_priority(opportunity),
                    rationale=f"Priority follows GapFinder priority {opportunity.priority.level} and score {opportunity.score.score}.",
                ),
                supporting_evidence_ids=opportunity.supporting_evidence_ids,
            )
        )

    top = gapfinder_output.opportunities[0]
    top_gap_title = top.gaps[0].title if top.gaps else top.statement
    recommendations.append(
        FeatureRecommendation(
            feature="Evidence-backed opportunity layer",
            action="Add",
            recommendation=f"Add an explicit opportunity layer mapping every evolved feature to Discovery evidence and GapFinder gaps, starting with '{top_gap_title}'.",
            why=top.statement,
            gap_solved=top_gap_title,
            business_value=f"Creates traceable differentiation across {len(gapfinder_output.opportunities)} identified opportunities.",
            technical_value=f"Adds traceability between {sum(len(o.supporting_evidence_ids) for o in gapfinder_output.opportunities)} evidence items, {len(gapfinder_output.opportunities)} gaps, and the roadmap.",
            innovation_value=f"Turns the product from a feature list into an evidence-grounded system covering {len(astra_output.shared_memory.claims)} original claims.",
            implementation_difficulty="Medium",
            priority=ImplementationPriority(level="Build Now", rationale="This is foundational for all later evolution decisions."),
            supporting_evidence_ids=top.supporting_evidence_ids,
        )
    )
    return recommendations


def _action_for_opportunity(opportunity: Opportunity) -> str:
    if opportunity.priority.level == "High":
        return "Modify"
    if opportunity.score.score >= 60:
        return "Merge"
    return "Keep"


def _recommendation_text(feature: str, action: str, opportunity: Opportunity) -> str:
    if action == "Modify":
        return f"Modify '{feature}' to directly solve the highest-confidence gap: {opportunity.gaps[0].title}."
    if action == "Merge":
        return f"Merge '{feature}' with related opportunity evidence so it becomes measurable and differentiated."
    return f"Keep '{feature}', but require evidence references before expanding scope."


def _difficulty(opportunity: Opportunity) -> str:
    if opportunity.score.technology_gap >= 80:
        return "High"
    if opportunity.score.coverage >= 45:
        return "Medium"
    return "Low"


def _priority(opportunity: Opportunity) -> str:
    if opportunity.priority.level == "High":
        return "Build Now"
    if opportunity.priority.level == "Medium":
        return "Build Later"
    return "Nice to Have"
