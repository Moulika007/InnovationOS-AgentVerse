"""Team and KPI planning engine for Strategy Agent."""

from agents.strategy.schema import StrategyRequest, SuccessMetric, TeamPlan, TeamRole


def generate_team_plan(request: StrategyRequest) -> TeamPlan:
    """Generate minimum team plan."""

    high_risks = sum(
        1
        for risk in (
            request.critic_output.technical_risks
            + request.critic_output.security_risks
            + request.critic_output.privacy_risks
            + request.critic_output.architecture_risks
            + request.critic_output.implementation_risks
        )
        if risk.severity in {"High Risk", "Critical"}
    )
    team_size = 4 if high_risks < 3 else 5
    roles = [
        TeamRole(role="Technical Lead / Architect", responsibilities=["Own architecture", "Review risk mitigations", "Guide implementation sequence"], allocation="1 full-time"),
        TeamRole(role="Backend / AI Engineer", responsibilities=["Build APIs", "Implement structured AI workflows", "Maintain schemas and prompts"], allocation="1 full-time"),
        TeamRole(role="Frontend / Product Engineer", responsibilities=["Build user workflows", "Expose evidence traceability", "Support adoption feedback"], allocation="1 full-time"),
        TeamRole(role="DevOps / QA Engineer", responsibilities=["CI/CD", "Testing", "Monitoring", "Deployment hardening"], allocation="0.5-1 full-time"),
    ]
    if team_size >= 5:
        roles.append(TeamRole(role="Security / Compliance Advisor", responsibilities=["Threat review", "Privacy controls", "Launch readiness"], allocation="0.25-0.5 full-time"))
    return TeamPlan(
        minimum_team_size=team_size,
        roles=roles,
        timeline="11-19 weeks across four phases, adjusted by Critic risk severity and team allocation.",
        supporting_references=["Critic.risks", "Evolution.feature_changes", "Strategy.roadmap"],
    )


def generate_success_metrics(request: StrategyRequest) -> list[SuccessMetric]:
    """Generate technical, business, performance, scalability, and adoption metrics."""

    project = request.astra_output.shared_memory.metadata.project_title
    return [
        SuccessMetric(
            category="Technical KPI",
            name="Evidence-backed recommendation coverage",
            target="100% of Strategy recommendations include prior-agent references.",
            why_it_matters=f"{project} must avoid unsupported architecture or implementation claims.",
            supporting_references=["Strategy absolute rules"],
        ),
        SuccessMetric(
            category="Business KPI",
            name="Opportunity-to-roadmap conversion",
            target="All high-priority GapFinder opportunities mapped to roadmap phases or explicit deferrals.",
            why_it_matters="Confirms business opportunities are translated into execution plans.",
            supporting_references=["GapFinder.opportunities"],
        ),
        SuccessMetric(
            category="Performance Metric",
            name="Workflow execution latency",
            target="Track p95 end-to-end ASTRA-to-Strategy runtime and reduce avoidable retries.",
            why_it_matters="Long workflows need predictable execution and observability.",
            supporting_references=["Strategy.execution_log", "Critic.execution_log"],
        ),
        SuccessMetric(
            category="Scalability Metric",
            name="Concurrent workflow capacity",
            target="Measure successful concurrent runs before production scaling decisions.",
            why_it_matters="Prevents premature Kubernetes or database complexity while preserving a scale path.",
            supporting_references=["Critic.architecture_review", "Strategy.scalability_plan"],
        ),
        SuccessMetric(
            category="Adoption Metric",
            name="Target-user activation",
            target="Track percentage of target users completing the core workflow after onboarding.",
            why_it_matters="ASTRA target users define whether the implementation strategy creates real user value.",
            supporting_references=["ASTRA.shared_memory.users"],
        ),
    ]
