"""Opportunity scoring for GapFinder."""

from agents.gapfinder.schema import Coverage, Gap, OpportunityScore, Priority


def score_opportunity(claim_id: str, coverage: Coverage, gaps: list[Gap]) -> OpportunityScore:
    """Calculate deterministic opportunity score, not novelty score."""

    gap_types = {gap.gap_type for gap in gaps}
    technology_gap = 85 if "technology" in gap_types else 35
    research_gap = 80 if "research" in gap_types else 30
    market_gap = 85 if "market" in gap_types else 35
    business_opportunity = 82 if "business" in gap_types else 40
    competition_density = _competition_density_score(coverage.similar_matches)
    coverage_score = round((1 - coverage.coverage_ratio) * 100)

    weighted = (
        technology_gap * 0.18
        + research_gap * 0.16
        + market_gap * 0.18
        + competition_density * 0.18
        + coverage_score * 0.18
        + business_opportunity * 0.12
    )
    score = int(round(max(0, min(100, weighted))))
    explanation = (
        "Weighted from technology gap, research gap, market gap, lower competition density, limited coverage, "
        f"and business opportunity: {technology_gap}, {research_gap}, {market_gap}, {competition_density}, "
        f"{coverage_score}, {business_opportunity}."
    )
    return OpportunityScore(
        claim_id=claim_id,
        score=score,
        technology_gap=technology_gap,
        research_gap=research_gap,
        market_gap=market_gap,
        competition_density=competition_density,
        coverage=coverage_score,
        business_opportunity=business_opportunity,
        explanation=explanation,
    )


def rank_priority(score: OpportunityScore, gap_count: int) -> Priority:
    """Rank opportunity priority from impact, ease, and business value."""

    impact = min(100, 45 + score.market_gap // 3 + score.coverage // 4 + gap_count * 4)
    ease = max(20, 85 - score.technology_gap // 3 - gap_count * 3)
    business_value = min(100, 35 + score.business_opportunity // 2 + score.competition_density // 5)
    combined = (impact * 0.4) + (ease * 0.25) + (business_value * 0.35)
    if score.score >= 70 and combined >= 62:
        level = "High"
    elif score.score >= 45:
        level = "Medium"
    else:
        level = "Low"
    rationale = (
        f"Priority is {level} because impact={impact}, ease={ease}, business_value={business_value}, "
        f"and opportunity_score={score.score}."
    )
    return Priority(
        level=level,
        impact=int(impact),
        ease_of_implementation=int(ease),
        business_value=int(business_value),
        rationale=rationale,
    )


def _competition_density_score(similar_matches: int) -> int:
    if similar_matches == 0:
        return 100
    if similar_matches <= 1:
        return 85
    if similar_matches <= 3:
        return 65
    if similar_matches <= 6:
        return 40
    return 20
