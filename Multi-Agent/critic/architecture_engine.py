"""Architecture review for Critic Agent."""

from agents.critic.schema import ArchitectureReview, Risk
from agents.evolution.schema import EvolutionOutput


def review_architecture(evolution_output: EvolutionOutput) -> ArchitectureReview:
    """Review evolved architecture recommendations."""

    ids = []
    for item in evolution_output.architecture_changes:
        ids.extend(item.supporting_evidence_ids)
    
    arch_recs = [a.recommended_architecture for a in evolution_output.architecture_changes]
    tech_areas = [t.area for t in evolution_output.technology_changes]
    feat_actions = [f.feature for f in evolution_output.feature_changes]

    main_arch = arch_recs[0] if arch_recs else "Modular AI pipeline architecture"
    
    strengths = [
        f"Modular separation of components for: {', '.join(feat_actions[:3]) if feat_actions else 'features'}.",
        f"Preserves evidence traceability across {len(ids)} evidence citations.",
        f"Targeted technical stack recommendations: {', '.join(tech_areas[:3]) if tech_areas else 'core tech'}.",
    ]
    
    weaknesses = [
        f"Cross-agent data contracts must be strictly enforced when passing outputs across {', '.join(tech_areas[:2]) if tech_areas else 'services'}.",
        f"State persistence for {main_arch} requires relational storage to prevent concurrency bottlenecks.",
        "Asynchronous vector lookup paths require explicit indexing lifecycle policy.",
    ]
    
    recommendations = [
        f"Add automated schema-version contract tests for {main_arch}.",
        f"Implement transactional persistence layer before scaling {', '.join(feat_actions[:2]) if feat_actions else 'features'}.",
        "Introduce centralized request correlation IDs and audit envelopes for all agent handoffs.",
    ]
    
    return ArchitectureReview(
        current_assessment=main_arch,
        strengths=strengths,
        weaknesses=weaknesses,
        recommendations=recommendations,
        risk_level="Medium Risk" if len(weaknesses) >= 3 else "Low Risk",
        supporting_evidence_ids=list(dict.fromkeys(ids))[:5],
    )


def architecture_risk(start_index: int, review: ArchitectureReview) -> Risk:
    """Create an architecture risk from the review."""

    return Risk(
        id=f"RSK-{start_index:03d}",
        category="Architecture",
        title="Architecture needs production hardening",
        description="The evolved architecture is modular but requires stronger operational boundaries before production use.",
        severity=review.risk_level,
        why="; ".join(review.weaknesses),
        affected_components=["Database", "FAISS", "FastAPI", "Agent workflow"],
        supporting_evidence_ids=review.supporting_evidence_ids,
        supporting_sources=review.recommendations,
        confidence=0.75,
    )
