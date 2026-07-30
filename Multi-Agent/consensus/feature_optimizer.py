"""Feature optimization."""

from agents.consensus.schema import ConsensusRequest, FeatureRecommendation


def optimize_features(request: ConsensusRequest) -> list[FeatureRecommendation]:
    """Optimize current and proposed features."""

    recommendations: list[FeatureRecommendation] = []
    for feature in request.evolution_output.feature_changes[:6]:
        action = "Improve" if feature.action in {"Modify", "Replace", "Merge"} else "Keep" if feature.action == "Keep" else "Add"
        priority = "High" if feature.priority.level == "Build Now" else "Medium"
        recommendations.append(
            FeatureRecommendation(
                feature=feature.feature,
                action=action,
                why=feature.why,
                expected_improvement=feature.business_value,
                difficulty=feature.implementation_difficulty,
                priority=priority,
                supporting_references=[f"Evolution.feature_changes:{feature.feature}", f"GapFinder.opportunities:{feature.gap_solved}"],
            )
        )
    for opportunity in request.gapfinder_output.opportunities[:3]:
        recommendations.append(
            FeatureRecommendation(
                feature=f"Gap solution for {opportunity.claim_id}",
                action="Add",
                why=opportunity.why,
                expected_improvement=opportunity.statement,
                difficulty="Medium",
                priority=opportunity.priority.level,
                supporting_references=[f"GapFinder.opportunities:{opportunity.claim_id}"],
            )
        )
    return recommendations

