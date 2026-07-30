"""Risk generation for Critic Agent."""

from agents.critic.schema import Risk
from agents.evolution.schema import EvolutionOutput
from agents.gapfinder.schema import GapFinderOutput


def generate_risks(gapfinder_output: GapFinderOutput, evolution_output: EvolutionOutput) -> list[Risk]:
    """Generate multidisciplinary risks from GapFinder and Evolution outputs."""

    risks: list[Risk] = []
    counter = 1
    for tech in evolution_output.technology_changes:
        risks.append(
            Risk(
                id=f"RSK-{counter:03d}",
                category="Technical",
                title=f"Technology recommendation may outpace validation: {tech.area}",
                description=tech.recommendation,
                severity=_risk_level("High" if "Requires" in " ".join(tech.tradeoffs) else "Medium"),
                why=tech.why,
                affected_components=[tech.area],
                supporting_evidence_ids=tech.supporting_evidence_ids,
                supporting_sources=[tech.why],
                confidence=0.76,
            )
        )
        counter += 1

    for feature in evolution_output.feature_changes:
        if feature.implementation_difficulty in {"Medium", "High"}:
            risks.append(
                Risk(
                    id=f"RSK-{counter:03d}",
                    category="Implementation",
                    title=f"{feature.action} feature may be harder than planned",
                    description=feature.recommendation,
                    severity="High Risk" if feature.implementation_difficulty == "High" else "Medium Risk",
                    why=feature.why,
                    affected_components=[feature.feature],
                    supporting_evidence_ids=feature.supporting_evidence_ids,
                    supporting_sources=[feature.gap_solved],
                    confidence=0.74,
                )
            )
            counter += 1

    for opportunity in gapfinder_output.opportunities:
        if opportunity.score.competition_density <= 40:
            risks.append(
                Risk(
                    id=f"RSK-{counter:03d}",
                    category="Business",
                    title=f"High competition for '{opportunity.claim_id}' (density score {opportunity.score.competition_density})",
                    description=opportunity.statement,
                    severity="Medium Risk",
                    why=opportunity.score.explanation,
                    affected_components=["Positioning", "Go-to-market", opportunity.claim_id],
                    supporting_evidence_ids=opportunity.supporting_evidence_ids,
                    supporting_sources=opportunity.supporting_urls,
                    confidence=0.7,
                )
            )
            counter += 1
        if opportunity.score.research_gap >= 80:
            risks.append(
                Risk(
                    id=f"RSK-{counter:03d}",
                    category="AI",
                    title=f"Thin research for '{opportunity.claim_id}' (research gap {opportunity.score.research_gap}%)",
                    description=opportunity.statement,
                    severity="High Risk",
                    why=opportunity.why,
                    affected_components=["AI reliability", "Research validation", opportunity.claim_id],
                    supporting_evidence_ids=opportunity.supporting_evidence_ids,
                    supporting_sources=opportunity.supporting_urls,
                    confidence=0.78,
                )
            )
            counter += 1

    if not risks:
        top = gapfinder_output.opportunities[0]
        risks.append(
            Risk(
                id="RSK-001",
                category="Technical",
                title="Evidence-backed roadmap still needs feasibility proof",
                description="The evolved product is structured, but implementation remains unproven.",
                severity="Low Risk",
                why=top.statement,
                affected_components=["Roadmap"],
                supporting_evidence_ids=top.supporting_evidence_ids,
                supporting_sources=top.supporting_urls,
                confidence=0.62,
            )
        )
    return risks


def _risk_level(label: str) -> str:
    if label == "High":
        return "High Risk"
    if label == "Critical":
        return "Critical"
    if label == "Low":
        return "Low Risk"
    return "Medium Risk"
