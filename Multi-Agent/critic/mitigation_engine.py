"""Mitigation generation for Critic Agent."""

from agents.critic.schema import Mitigation, Risk


def generate_mitigations(risks: list[Risk]) -> list[Mitigation]:
    """Generate one mitigation per identified risk."""

    return [
        Mitigation(
            risk_id=risk.id,
            mitigation=_mitigation_text(risk),
            priority=_priority(risk),
            alternative_solution=_alternative(risk),
            expected_impact=_impact(risk),
            owner_role=_owner(risk),
        )
        for risk in risks
    ]


def _priority(risk: Risk) -> str:
    if risk.severity == "Critical":
        return "Immediate"
    if risk.severity == "High Risk":
        return "High"
    if risk.severity == "Medium Risk":
        return "Medium"
    return "Low"


def _mitigation_text(risk: Risk) -> str:
    # Build a detailed, risk-specific mitigation text dynamically
    base_text = ""
    components_str = ", ".join(risk.affected_components) if risk.affected_components else "impacted subsystems"
    
    if risk.category == "Technical":
        base_text = (
            f"Conduct feasibility verification and spike testing for the recommended choice in '{risk.title}'. "
            f"Set up developer guardrails and automated benchmarking to validate performance, reliability, and library "
            f"compatibility for: {components_str}."
        )
    elif risk.category == "Implementation":
        base_text = (
            f"Formulate a phased engineering timeline for '{risk.title}'. "
            f"Define strict interface contracts, mock critical components for early integration testing, and schedule "
            f"reviews targeting code design and bottlenecks in: {components_str}."
        )
    elif risk.category == "Business":
        base_text = (
            f"Formulate a product positioning and differentiation roadmap to address: '{risk.title}'. "
            f"Conduct early pilot feedback loops, user interviews, and competitor landscape reviews targeting "
            f"the whitespace opportunities in: {components_str}."
        )
    elif risk.category == "AI":
        base_text = (
            f"Implement rigorous evaluation metrics, test dataset validation, and model sanity checks to verify reliability. "
            f"Address concerns on '{risk.title}' by introducing human-in-the-loop review, automated regression tests, "
            f"and error-margin telemetry for: {components_str}."
        )
    elif risk.category == "Security":
        base_text = f"Add authentication, authorization, rate limiting, request validation, and audit logging to secure: {components_str}."
    elif risk.category == "Privacy":
        base_text = f"Classify data, redact sensitive fields, encrypt persisted records, and enforce consent-aware retention on: {components_str}."
    elif risk.category == "Architecture":
        base_text = f"Add repository boundaries, schema-version compatibility tests, and explicit operational runbooks for: {components_str}."
    elif risk.category == "Patent & Legal":
        base_text = f"Run formal legal and license review for: {components_str} before commercial use."
    else:
        base_text = f"Prototype the '{risk.title}' recommendation with measurable acceptance criteria before committing to full implementation."

    return f"{base_text} Specifically mitigates the risk: {risk.description}"


def _alternative(risk: Risk) -> str:
    if risk.category in {"Technical", "Implementation"}:
        return "Ship a narrower workflow that preserves evidence traceability and defer high-complexity automation."
    if risk.category == "Business":
        return "Start with a niche target segment from ASTRA instead of a broad market launch."
    if risk.category in {"Security", "Privacy"}:
        return "Keep the system private/internal until controls are implemented."
    return "Defer the recommendation until Critic and Strategy agents confirm readiness."


def _impact(risk: Risk) -> str:
    return f"Reduces {risk.severity.lower()} exposure in {', '.join(risk.affected_components[:3])}."


def _owner(risk: Risk) -> str:
    owners = {
        "Technical": "Technical Lead",
        "Business": "Product Manager",
        "Security": "Security Engineer",
        "Privacy": "Privacy Lead",
        "Architecture": "Software Architect",
        "Implementation": "Engineering Manager",
        "Scalability": "Cloud Architect",
        "AI": "AI Research Lead",
        "Patent & Legal": "Legal Reviewer",
    }
    return owners.get(risk.category, "Product Owner")
