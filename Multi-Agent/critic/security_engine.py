"""Security and privacy assessment for Critic Agent."""

from agents.critic.schema import Risk, SecurityIssue
from agents.evolution.schema import EvolutionOutput


def generate_security_issues(evolution_output: EvolutionOutput) -> list[SecurityIssue]:
    """Generate security and privacy issues from Evolution recommendations."""

    ids = _evidence_ids(evolution_output)
    tech_names = [t.area for t in evolution_output.technology_changes] or ["AI agent pipeline"]
    feature_names = [f.feature for f in evolution_output.feature_changes] or ["core features"]
    
    tech_str = ", ".join(tech_names[:3])
    feat_str = ", ".join(feature_names[:3])

    return [
        SecurityIssue(
            issue=f"Prompt injection & untrusted output in {feat_str}",
            severity="High Risk",
            attack_or_failure_mode=f"User queries or retrieved evidence targeting '{feat_str}' could attempt prompt injection to bypass model constraints.",
            mitigation=f"Enforce strict schema validation and evidence citation verification for all inputs processing {feat_str}.",
            supporting_evidence_ids=ids,
        ),
        SecurityIssue(
            issue=f"Data leakage in shared memory for {tech_str}",
            severity="Medium Risk",
            attack_or_failure_mode=f"Shared memory state across {tech_str} accumulates project context that may contain sensitive credentials or user data.",
            mitigation=f"Classify and redact memory fields before persistence; encrypt stored records for {tech_str}.",
            supporting_evidence_ids=ids,
        ),
        SecurityIssue(
            issue=f"Unauthenticated API endpoints for {feat_str}",
            severity="Medium Risk",
            attack_or_failure_mode=f"Endpoints powering '{feat_str}' lack rate limiting and role-based access control.",
            mitigation=f"Implement OAuth2/JWT authentication, rate limiting, and request payload bounds across all {feat_str} routes.",
            supporting_evidence_ids=ids,
        ),
    ]


def security_risks_from_issues(start_index: int, issues: list[SecurityIssue]) -> list[Risk]:
    """Convert security issues to risk records."""

    risks: list[Risk] = []
    for offset, issue in enumerate(issues, start=start_index):
        category = "Privacy" if "leakage" in issue.issue.lower() else "Security"
        risks.append(
            Risk(
                id=f"RSK-{offset:03d}",
                category=category,
                title=issue.issue,
                description=issue.attack_or_failure_mode,
                severity=issue.severity,
                why=issue.mitigation,
                affected_components=["API", "Shared Memory", "LLM Boundary"],
                supporting_evidence_ids=issue.supporting_evidence_ids,
                supporting_sources=[issue.issue],
                confidence=0.72,
            )
        )
    return risks


def _evidence_ids(evolution_output: EvolutionOutput) -> list[str]:
    ids: list[str] = []
    for group in [
        evolution_output.evolution_versions,
        evolution_output.feature_changes,
        evolution_output.technology_changes,
        evolution_output.architecture_changes,
        evolution_output.workflow_changes,
        evolution_output.innovation_opportunities,
    ]:
        for item in group:
            ids.extend(getattr(item, "supporting_evidence_ids", []))
    return list(dict.fromkeys(ids))[:5]
