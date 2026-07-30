"""Coverage classification for GapFinder."""

from statistics import mean

from agents.discovery.schema import EvidenceCollection, EvidenceItem
from agents.gapfinder.config import GapFinderSettings
from agents.gapfinder.schema import Coverage, CoverageStatus, SimilarityBand


def classify_similarity(top_score: float, settings: GapFinderSettings) -> SimilarityBand:
    """Classify the top Discovery similarity score."""

    if top_score <= 0:
        return "No Similarity"
    if top_score >= settings.high_similarity_threshold:
        return "High Similarity"
    if top_score >= settings.medium_similarity_threshold:
        return "Medium Similarity"
    return "Low Similarity"


def analyze_coverage(collection: EvidenceCollection, settings: GapFinderSettings) -> Coverage:
    """Determine coverage for one claim from Discovery evidence only."""

    evidence = sorted(collection.evidence, key=lambda item: item.similarity_score, reverse=True)
    top_score = evidence[0].similarity_score if evidence else 0.0
    average_score = mean(item.similarity_score for item in evidence) if evidence else 0.0
    similar_matches = sum(1 for item in evidence if item.similarity_score >= settings.medium_similarity_threshold)
    source_diversity = len({item.source_type for item in evidence})
    coverage_ratio = min(1.0, (top_score * 0.55) + (min(similar_matches, 5) / 5 * 0.3) + (min(source_diversity, 4) / 4 * 0.15))
    band = classify_similarity(top_score, settings)
    status = _coverage_status(band, similar_matches, coverage_ratio, evidence)
    rationale = _rationale(status, top_score, similar_matches, len(evidence), source_diversity)

    return Coverage(
        claim_id=collection.claim.id,
        status=status,
        similarity_band=band,
        top_similarity_score=round(top_score, 4),
        average_similarity_score=round(average_score, 4),
        similar_matches=similar_matches,
        total_evidence=len(evidence),
        coverage_ratio=round(coverage_ratio, 4),
        rationale=rationale,
    )


def top_evidence(evidence: list[EvidenceItem], limit: int = 3) -> list[EvidenceItem]:
    """Return top evidence in deterministic similarity order."""

    return sorted(evidence, key=lambda item: (-item.similarity_score, item.source_type, item.title))[:limit]


def _coverage_status(
    band: SimilarityBand,
    similar_matches: int,
    coverage_ratio: float,
    evidence: list[EvidenceItem],
) -> CoverageStatus:
    if not evidence or band == "No Similarity":
        return "Missing entirely"
    if band == "High Similarity" and similar_matches >= 3 and coverage_ratio >= 0.72:
        return "Already solved"
    if band in {"High Similarity", "Medium Similarity"} and similar_matches >= 1:
        return "Partially solved"
    return "Poorly implemented"


def _rationale(status: CoverageStatus, top_score: float, similar_matches: int, total: int, source_diversity: int) -> str:
    if status == "Already solved":
        return (
            f"Discovery found {similar_matches} medium-or-higher matches across {source_diversity} source types; "
            f"the strongest similarity is {top_score:.2f}."
        )
    if status == "Partially solved":
        return (
            f"Discovery found some relevant evidence, but only {similar_matches} of {total} items reached medium similarity; "
            f"coverage remains incomplete."
        )
    if status == "Poorly implemented":
        return (
            f"Discovery evidence exists, but the strongest similarity is only {top_score:.2f}, indicating weak fit to the claim."
        )
    return "Discovery supplied no usable similar evidence for this claim."
