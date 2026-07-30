"""Gap and opportunity generation for GapFinder."""

from collections import Counter

from agents.astra.schema import AgentOutput as AstraOutput, Claim
from agents.discovery.schema import EvidenceCollection, EvidenceItem
from agents.gapfinder.coverage import top_evidence
from agents.gapfinder.schema import Coverage, Gap, Opportunity
from agents.gapfinder.scoring import rank_priority, score_opportunity


BUSINESS_TERMS = {
    "Subscription": ["subscription", "pricing", "plan", "monthly"],
    "Enterprise": ["enterprise", "admin", "compliance", "sso", "governance"],
    "B2B": ["b2b", "workflow", "team", "company", "business"],
    "B2C": ["consumer", "personal", "mobile", "user app"],
    "Government": ["government", "public sector", "policy", "municipal"],
    "Healthcare": ["clinical", "patient", "hospital", "healthcare"],
    "Education": ["student", "teacher", "school", "course"],
}

MARKET_SEGMENTS = [
    "Students",
    "Teachers",
    "Doctors",
    "Small Businesses",
    "Government",
    "Startups",
    "Developing Countries",
    "Offline Users",
    "Accessibility",
]


def build_opportunity(
    astra_output: AstraOutput,
    claim: Claim,
    collection: EvidenceCollection,
    coverage: Coverage,
) -> Opportunity:
    """Build the primary evidence-bound opportunity for one claim."""

    evidence = top_evidence(collection.evidence)
    gaps = [
        *_feature_gaps(claim, coverage, evidence),
        *_technology_gaps(astra_output, claim, evidence),
        *_research_gaps(claim, collection.evidence),
        *_market_gaps(astra_output, claim, evidence),
        *_business_gaps(astra_output, claim, evidence),
    ]
    if not gaps:
        gaps.append(_residual_gap(claim, coverage, evidence))

    score = score_opportunity(claim.id, coverage, gaps)
    priority = rank_priority(score, len(gaps))
    ids, urls = _evidence_refs(evidence)
    statement = _statement(claim, coverage, gaps)
    confidence = _confidence(coverage, len(gaps), len(evidence))
    return Opportunity(
        claim_id=claim.id,
        statement=statement,
        why=gaps[0].why_it_matters,
        gaps=gaps,
        score=score,
        priority=priority,
        confidence=confidence,
        supporting_evidence_ids=ids,
        supporting_urls=urls,
    )


def split_gaps(opportunities: list[Opportunity]) -> tuple[list[Gap], list[Gap], list[Gap], list[Gap], list[Gap]]:
    """Flatten opportunities into gap-type lists."""

    gaps = [gap for opportunity in opportunities for gap in opportunity.gaps]
    return (
        [gap for gap in gaps if gap.gap_type == "feature"],
        [gap for gap in gaps if gap.gap_type == "technology"],
        [gap for gap in gaps if gap.gap_type == "research"],
        [gap for gap in gaps if gap.gap_type == "market"],
        [gap for gap in gaps if gap.gap_type == "business"],
    )


def _feature_gaps(claim: Claim, coverage: Coverage, evidence: list[EvidenceItem]) -> list[Gap]:
    if coverage.status == "Already solved":
        return []
    ids, urls = _evidence_refs(evidence)
    top_title = evidence[0].title if evidence else "no matching evidence"
    return [
        Gap(
            claim_id=claim.id,
            gap_type="feature",
            title=f"Incomplete coverage for '{claim.text[:60]}'",
            description=f"Only {coverage.similar_matches} of {coverage.total_evidence} evidence items match '{claim.text}' (top: '{top_title}', similarity {coverage.top_similarity_score:.2f}).",
            why_it_matters=f"With {coverage.status.lower()} status and {coverage.coverage_ratio:.0%} coverage, a focused implementation can target the unsatisfied parts of this claim.",
            supporting_evidence_ids=ids,
            supporting_urls=urls,
            confidence=_gap_confidence(coverage, evidence),
        )
    ]


def _technology_gaps(astra_output: AstraOutput, claim: Claim, evidence: list[EvidenceItem]) -> list[Gap]:
    evidence_text = _combined_evidence_text(evidence)
    missing = [
        technology.name
        for technology in astra_output.shared_memory.technologies
        if technology.name.lower() not in evidence_text
    ]
    if not missing:
        return []
    ids, urls = _evidence_refs(evidence)
    return [
        Gap(
            claim_id=claim.id,
            gap_type="technology",
            title=f"Missing technologies: {', '.join(missing[:3])}",
            description=f"For '{claim.text}', {len(missing)} project technologies are absent in {len(evidence)} evidence items: {', '.join(missing[:5])}.",
            why_it_matters=f"Competitors don't visibly use {', '.join(missing[:3])} — adopting these creates a sharper technical position for this claim.",
            supporting_evidence_ids=ids,
            supporting_urls=urls,
            confidence=min(0.9, 0.45 + len(missing) * 0.08),
        )
    ]


def _research_gaps(claim: Claim, evidence: list[EvidenceItem]) -> list[Gap]:
    source_counts = Counter(item.source_type for item in evidence)
    paper_count = source_counts.get("papers", 0)
    patent_count = source_counts.get("patents", 0)
    if paper_count > 1 and patent_count > 0:
        return []
    top = top_evidence(evidence)
    ids, urls = _evidence_refs(top)
    missing_parts = []
    if paper_count <= 1:
        missing_parts.append(f"only {paper_count} research paper(s)")
    if patent_count == 0:
        missing_parts.append("no patent evidence")
    return [
        Gap(
            claim_id=claim.id,
            gap_type="research",
            title=f"Thin research for '{claim.text[:50]}'",
            description=f"Discovery found {', '.join(missing_parts)} across {len(evidence)} total items for this claim.",
            why_it_matters=f"With {paper_count} paper(s) and {patent_count} patent(s), there's room to define stronger methods and defensible evidence for '{claim.text[:50]}'.",
            supporting_evidence_ids=ids,
            supporting_urls=urls,
            confidence=0.74 if evidence else 0.45,
        )
    ]


def _market_gaps(astra_output: AstraOutput, claim: Claim, evidence: list[EvidenceItem]) -> list[Gap]:
    evidence_text = _combined_evidence_text(evidence)
    user_names = [user.name for user in astra_output.shared_memory.users]
    unserved = [name for name in user_names if name.lower() not in evidence_text]
    segment_gaps = [segment for segment in MARKET_SEGMENTS if segment.lower() in claim.text.lower() and segment.lower() not in evidence_text]
    targets = unserved or segment_gaps
    if not targets:
        return []
    ids, urls = _evidence_refs(evidence)
    return [
        Gap(
            claim_id=claim.id,
            gap_type="market",
            title=f"Underserved: {', '.join(targets[:3])}",
            description=f"For '{claim.text}', {len(evidence)} evidence items don't clearly serve: {', '.join(targets[:5])}.",
            why_it_matters=f"Targeting {', '.join(targets[:3])} — named but weakly covered in evidence — can differentiate this feature and improve adoption.",
            supporting_evidence_ids=ids,
            supporting_urls=urls,
            confidence=min(0.88, 0.5 + len(targets) * 0.07),
        )
    ]


def _business_gaps(astra_output: AstraOutput, claim: Claim, evidence: list[EvidenceItem]) -> list[Gap]:
    evidence_text = _combined_evidence_text(evidence)
    category = astra_output.shared_memory.metadata.business_category
    candidate_models = [category]
    candidate_models.extend(name for name, terms in BUSINESS_TERMS.items() if any(term in claim.text.lower() for term in terms))
    missing = [model for model in dict.fromkeys(candidate_models) if model and model.lower() not in evidence_text]
    if not missing:
        return []
    ids, urls = _evidence_refs(evidence)
    return [
        Gap(
            claim_id=claim.id,
            gap_type="business",
            title=f"No evidence for: {', '.join(missing[:3])} model",
            description=f"For '{claim.text}', {len(evidence)} evidence items don't cover business angles: {', '.join(missing[:4])}.",
            why_it_matters=f"A clearer {', '.join(missing[:2])} go-to-market angle can turn this technical gap into a monetizable opportunity.",
            supporting_evidence_ids=ids,
            supporting_urls=urls,
            confidence=0.68,
        )
    ]


def _residual_gap(claim: Claim, coverage: Coverage, evidence: list[EvidenceItem]) -> Gap:
    ids, urls = _evidence_refs(evidence)
    return Gap(
        claim_id=claim.id,
        gap_type="feature",
        title=f"Execution gap for '{claim.text[:50]}'",
        description=f"'{claim.text}' appears {coverage.status.lower()} ({coverage.coverage_ratio:.0%} coverage), but {len(evidence)} evidence items still leave room for better execution.",
        why_it_matters=f"Even at {coverage.coverage_ratio:.0%} coverage, execution quality, integration depth, or user specificity can differentiate this claim.",
        supporting_evidence_ids=ids,
        supporting_urls=urls,
        confidence=max(0.35, 1 - coverage.coverage_ratio),
    )


def _statement(claim: Claim, coverage: Coverage, gaps: list[Gap]) -> str:
    lead = gaps[0]
    return f"{lead.title}: current evidence is {coverage.status.lower()} for '{claim.text}', because {lead.description.lower()}"


def _combined_evidence_text(evidence: list[EvidenceItem]) -> str:
    return " ".join(
        f"{item.title} {item.description} {' '.join(str(value) for value in item.metadata.values())}"
        for item in evidence
    ).lower()


def _evidence_refs(evidence: list[EvidenceItem]) -> tuple[list[str], list[str]]:
    ids = [item.embedding_id for item in evidence]
    urls = [str(item.url) for item in evidence]
    return ids, urls


def _gap_confidence(coverage: Coverage, evidence: list[EvidenceItem]) -> float:
    if not evidence:
        return 0.35
    return round(max(0.4, min(0.9, 0.95 - coverage.coverage_ratio + min(len(evidence), 3) * 0.05)), 2)


def _confidence(coverage: Coverage, gap_count: int, evidence_count: int) -> float:
    base = 0.45 + min(evidence_count, 5) * 0.06 + min(gap_count, 5) * 0.03
    if coverage.status == "Already solved":
        base -= 0.15
    return round(max(0.2, min(0.92, base)), 2)
