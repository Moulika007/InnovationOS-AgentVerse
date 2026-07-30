"""Roadmap and development task engine for Strategy Agent."""

from agents.strategy.schema import DevelopmentTask, RoadmapPhase, StrategyRequest


def generate_roadmap(request: StrategyRequest) -> list[RoadmapPhase]:
    """Generate four implementation phases."""

    return [
        RoadmapPhase(
            phase="Phase 1",
            objectives=["Establish validated architecture", "Implement core workflow contracts", "Close immediate Critic risks"],
            deliverables=["Strategy-backed technical specification", "Database schema", "Core API contracts", "Risk mitigation backlog"],
            dependencies=["ASTRA, Discovery, GapFinder, Evolution, and Critic outputs"],
            estimated_duration="2-4 weeks",
            difficulty="Medium",
            supporting_references=["Critic.mitigation_strategies", "Evolution.architecture_changes"],
        ),
        RoadmapPhase(
            phase="Phase 2",
            objectives=["Build MVP product workflows", "Implement evidence traceability", "Add authentication and audit logging"],
            deliverables=["Backend services", "User-facing workflow UI", "Evidence and plan persistence", "Auth baseline"],
            dependencies=["Phase 1 architecture and schemas"],
            estimated_duration="4-6 weeks",
            difficulty="High",
            supporting_references=["Evolution.feature_changes", "GapFinder.opportunities", "Critic.security_issues"],
        ),
        RoadmapPhase(
            phase="Phase 3",
            objectives=["Harden deployment", "Add monitoring", "Improve scalability and cost controls"],
            deliverables=["Staging environment", "CI/CD pipeline", "Observability dashboards", "Background processing"],
            dependencies=["Phase 2 MVP workflows"],
            estimated_duration="3-5 weeks",
            difficulty="Medium",
            supporting_references=["Critic.readiness_scores", "Critic.cost_estimates"],
        ),
        RoadmapPhase(
            phase="Phase 4",
            objectives=["Prepare production launch", "Validate KPIs", "Plan next innovation loop"],
            deliverables=["Production release candidate", "Runbooks", "Performance report", "Adoption metrics review"],
            dependencies=["Phase 3 staging and monitoring"],
            estimated_duration="2-4 weeks",
            difficulty="Medium",
            supporting_references=["Evolution.evolution_versions", "Strategy.kpis"],
        ),
    ]


def generate_development_tasks(request: StrategyRequest) -> list[DevelopmentTask]:
    """Generate prioritized development tasks."""

    tasks = [
        DevelopmentTask(
            id="ST-001",
            area="Backend",
            title="Implement validated Strategy API contracts",
            description="Expose structured Strategy run contracts and reject incomplete previous-agent outputs.",
            priority="Critical",
            dependencies=[],
            supporting_references=["StrategyRequest", "CriticOutput"],
        ),
        DevelopmentTask(
            id="ST-002",
            area="Database",
            title="Create Strategy persistence tables",
            description="Persist architecture, roadmap, development tasks, deployment plan, and team plan in SQLite.",
            priority="High",
            dependencies=["ST-001"],
            supporting_references=["Strategy database requirement"],
        ),
        DevelopmentTask(
            id="ST-003",
            area="AI",
            title="Enforce evidence-bound planning",
            description="Attach prior-agent references to every architecture, technology, roadmap, task, and KPI recommendation.",
            priority="Critical",
            dependencies=["ST-001"],
            supporting_references=["Discovery.collections", "GapFinder.opportunities", "Evolution.recommendations"],
        ),
        DevelopmentTask(
            id="ST-004",
            area="Security",
            title="Convert Critic risks into mitigation tasks",
            description="Create implementation work for each Critic risk and mitigation strategy.",
            priority="High",
            dependencies=["ST-003"],
            risk_ids=_risk_ids(request),
            supporting_references=["Critic.mitigation_strategies"],
        ),
        DevelopmentTask(
            id="ST-005",
            area="Deployment",
            title="Build staging and production deployment path",
            description="Add CI/CD, rollback, environment configuration, logging, and monitoring for production readiness.",
            priority="High",
            dependencies=["ST-001", "ST-002"],
            supporting_references=["Critic.readiness_scores", "Critic.cost_estimates"],
        ),
        DevelopmentTask(
            id="ST-006",
            area="Testing",
            title="Add domain fixture coverage",
            description="Verify healthcare, education, finance, agriculture, and automotive strategy generation.",
            priority="High",
            dependencies=["ST-001"],
            supporting_references=["Strategy testing requirement"],
        ),
        DevelopmentTask(
            id="ST-007",
            area="Documentation",
            title="Document Strategy architecture and operations",
            description="Explain purpose, roadmap logic, technology recommendation, deployment, infrastructure, and testing.",
            priority="Medium",
            dependencies=["ST-001", "ST-005"],
            supporting_references=["Strategy README requirement"],
        ),
    ]
    # Build a lookup dict for risks to get titles
    risks_by_id = {}
    for r in (
        request.critic_output.technical_risks
        + request.critic_output.business_risks
        + request.critic_output.security_risks
        + request.critic_output.privacy_risks
        + request.critic_output.architecture_risks
        + request.critic_output.implementation_risks
    ):
        risks_by_id[r.id] = r.title

    for index, mitigation in enumerate(request.critic_output.mitigation_strategies[:5], start=8):
        risk_title = risks_by_id.get(mitigation.risk_id, "")
        display_title = f"Mitigate {mitigation.risk_id}: {risk_title}" if risk_title else f"Mitigate {mitigation.risk_id}"
        if len(display_title) > 90:
            display_title = display_title[:87] + "..."

        tasks.append(
            DevelopmentTask(
                id=f"ST-{index:03d}",
                area="Security" if "security" in mitigation.mitigation.lower() else "Product",
                title=display_title,
                description=mitigation.mitigation,
                priority="High" if mitigation.priority in {"Immediate", "High"} else "Medium",
                dependencies=["ST-004"],
                risk_ids=[mitigation.risk_id],
                supporting_references=[f"Critic.mitigation_strategies:{mitigation.risk_id}"],
            )
        )
    return tasks


def _risk_ids(request: StrategyRequest) -> list[str]:
    risks = (
        request.critic_output.technical_risks
        + request.critic_output.business_risks
        + request.critic_output.security_risks
        + request.critic_output.privacy_risks
        + request.critic_output.architecture_risks
        + request.critic_output.implementation_risks
    )
    return [risk.id for risk in risks]
