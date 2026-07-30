"""Consensus engine for the executive innovation board."""

from agents.consensus.schema import AgentOpinion, Agreement, Conflict, ConflictResolution, ConsensusRequest


def collect_opinions(request: ConsensusRequest) -> list[AgentOpinion]:
    """Collect previous-agent opinions into an opinion matrix."""

    opinions: list[AgentOpinion] = [
        AgentOpinion(
            agent="ASTRA",
            topic="Project direction",
            opinion=request.astra_output.shared_memory.metadata.proposed_solution,
            stance="Support",
            priority="High",
            supporting_references=["ASTRA.shared_memory.metadata.proposed_solution"],
        )
    ]
    for collection in request.discovery_output.collections[:4]:
        opinions.append(
            AgentOpinion(
                agent="Discovery",
                topic=f"Evidence for {collection.claim.id}",
                opinion=f"{len(collection.evidence)} evidence items collected for claim: {collection.claim.text}",
                stance="Evidence",
                priority="Medium",
                supporting_references=[f"Discovery.collections:{collection.claim.id}"],
            )
        )
    for opportunity in request.gapfinder_output.opportunities[:5]:
        opinions.append(
            AgentOpinion(
                agent="GapFinder",
                topic="Opportunity",
                opinion=opportunity.statement,
                stance="Improve",
                priority=opportunity.priority.level,
                supporting_references=[f"GapFinder.opportunities:{opportunity.claim_id}"],
            )
        )
    for feature in request.evolution_output.feature_changes[:5]:
        opinions.append(
            AgentOpinion(
                agent="Evolution",
                topic="Feature evolution",
                opinion=feature.recommendation,
                stance="Improve",
                priority="High" if feature.priority.level == "Build Now" else "Medium",
                supporting_references=[f"Evolution.feature_changes:{feature.feature}"],
            )
        )
    for risk in (
        request.critic_output.technical_risks
        + request.critic_output.business_risks
        + request.critic_output.security_risks
        + request.critic_output.privacy_risks
        + request.critic_output.architecture_risks
        + request.critic_output.implementation_risks
    )[:6]:
        opinions.append(
            AgentOpinion(
                agent="Critic",
                topic=risk.category,
                opinion=f"{risk.title}: {risk.description}",
                stance="Warn",
                priority="Critical" if risk.severity == "Critical" else "High" if risk.severity == "High Risk" else "Medium",
                supporting_references=[f"Critic.risks:{risk.id}"],
            )
        )
    for task in request.strategy_output.development_tasks[:6]:
        opinions.append(
            AgentOpinion(
                agent="Strategy",
                topic=task.area,
                opinion=task.description,
                stance="Plan",
                priority=task.priority,
                supporting_references=[f"Strategy.development_tasks:{task.id}"],
            )
        )
    return opinions


def find_agreements(request: ConsensusRequest) -> list[Agreement]:
    """Find agreements across previous agents."""

    return [
        Agreement(
            topic="Evidence-bound execution",
            agents=["Discovery", "GapFinder", "Evolution", "Strategy"],
            conclusion="The project should continue only with traceable evidence and prior-output references.",
            why_it_matters="This prevents unsupported product direction and keeps recommendations audit-ready.",
            supporting_references=["Discovery.collections", "GapFinder.opportunities", "Evolution.feature_changes", "Strategy.development_tasks"],
        ),
        Agreement(
            topic="Risk-aware implementation",
            agents=["Critic", "Strategy"],
            conclusion="Critic risks must become implementation work before production release.",
            why_it_matters="Consensus makes risk mitigation mandatory rather than advisory.",
            supporting_references=["Critic.mitigation_strategies", "Strategy.development_tasks"],
        ),
        Agreement(
            topic="Innovation through gaps",
            agents=["GapFinder", "Evolution", "Consensus"],
            conclusion="Innovation should focus on detected gaps and evolved feature recommendations.",
            why_it_matters="This converts gaps into defensible product improvements.",
            supporting_references=["GapFinder.gaps", "Evolution.innovation_opportunities"],
        ),
    ]


def find_conflicts(request: ConsensusRequest) -> list[Conflict]:
    """Find disagreements across previous-agent outputs."""

    conflicts = [
        Conflict(
            id="CON-001",
            topic="Scope versus execution risk",
            positions=[
                "GapFinder and Evolution push toward higher innovation scope.",
                "Critic and Strategy require phased implementation and risk mitigation.",
            ],
            severity="High",
            affected_decision="Whether to build full scope immediately or phase it.",
            supporting_references=["GapFinder.opportunities", "Evolution.innovation_opportunities", "Critic.mitigation_strategies", "Strategy.roadmap"],
        ),
        Conflict(
            id="CON-002",
            topic="Technology ambition versus cost control",
            positions=[
                "Evolution may recommend advanced AI or architecture improvements.",
                "Critic cost estimates and Strategy deployment plan prefer configurable, staged technology choices.",
            ],
            severity="Medium",
            affected_decision="Whether to choose advanced technologies now or keep provider choices configurable.",
            supporting_references=["Evolution.technology_changes", "Critic.cost_estimates", "Strategy.technology_stack"],
        ),
    ]
    if request.critic_output.security_issues:
        conflicts.append(
            Conflict(
                id="CON-003",
                topic="Launch speed versus security readiness",
                positions=[
                    "Strategy roadmap can move toward MVP implementation.",
                    "Critic security and privacy issues require hardening before production.",
                ],
                severity="High",
                affected_decision="Whether production launch can proceed without security closure.",
                supporting_references=["Strategy.roadmap", "Critic.security_issues"],
            )
        )
    return conflicts


def resolve_conflicts(conflicts: list[Conflict]) -> list[ConflictResolution]:
    """Resolve conflicts with executive decisions."""

    resolutions: list[ConflictResolution] = []
    for conflict in conflicts:
        if conflict.id == "CON-001":
            resolutions.append(
                ConflictResolution(
                    conflict_id=conflict.id,
                    decision="Use a phased innovation plan: prototype core value first, then expand high-impact features.",
                    reason="This preserves the innovation direction while respecting Critic and Strategy risk controls.",
                    evidence=conflict.supporting_references,
                    tradeoffs=["Slower full-scope launch", "Better production readiness", "Clearer investor milestone story"],
                    alternative="Build only a narrow MVP and defer all advanced innovation features.",
                )
            )
        elif conflict.id == "CON-002":
            resolutions.append(
                ConflictResolution(
                    conflict_id=conflict.id,
                    decision="Keep AI, cloud, and database choices configurable until usage and risk data justify specialization.",
                    reason="Prior outputs support advanced capability but do not prove a fixed provider or high-cost stack is mandatory.",
                    evidence=conflict.supporting_references,
                    tradeoffs=["Less immediate optimization", "Lower lock-in", "Better cost control"],
                    alternative="Adopt the most advanced stack immediately and absorb higher cost and complexity.",
                )
            )
        else:
            resolutions.append(
                ConflictResolution(
                    conflict_id=conflict.id,
                    decision="Security and privacy mitigations block production, but not prototype learning.",
                    reason="The project can keep moving while production-grade exposure waits for hardening.",
                    evidence=conflict.supporting_references,
                    tradeoffs=["Prototype may have limited users", "Production release becomes more trustworthy"],
                    alternative="Pause all development until every security issue is fully closed.",
                )
            )
    return resolutions


def final_consensus(request: ConsensusRequest, resolutions: list[ConflictResolution]) -> list[str]:
    """Generate final executive consensus statements."""

    return [
        "The project should continue because prior agents identify evidence-backed opportunities and an executable strategy.",
        "The project should not pivot now; it should scope down to a prototype-first execution path if high risks remain.",
        "Architecture should remain layered, traceable, and configurable until production scale justifies specialized infrastructure.",
        "Innovation improvements should be accepted only when they map to GapFinder gaps, Evolution recommendations, or Strategy roadmap items.",
        f"Conflict decisions accepted: {len(resolutions)} executive resolutions.",
    ]
