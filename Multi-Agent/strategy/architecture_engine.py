"""Architecture planning engine for Strategy Agent."""

from agents.strategy.schema import ArchitectureComponent, ArchitecturePlan, StrategyRequest


def generate_architecture_plan(request: StrategyRequest) -> ArchitecturePlan:
    """Generate an evidence-bound solution architecture plan."""

    metadata = request.astra_output.shared_memory.metadata
    references = _core_references(request)
    risk_adjustments = [
        f"Address {mitigation.risk_id}: {mitigation.mitigation}"
        for mitigation in request.critic_output.mitigation_strategies[:5]
    ]
    components = [
        ArchitectureComponent(
            name="Client Experience",
            responsibility="Expose user workflows for the target users identified by ASTRA.",
            why_it_exists=f"ASTRA identifies {', '.join(user.name for user in request.astra_output.shared_memory.users[:3]) or 'target users'} as primary users.",
            dependencies=["API Gateway", "Authentication"],
            supporting_references=["ASTRA.shared_memory.users", "ASTRA.shared_memory.metadata"],
        ),
        ArchitectureComponent(
            name="Application API",
            responsibility="Coordinate product workflows, validation, persistence, and AI orchestration.",
            why_it_exists="Evolution recommends implementation changes that need a stable backend boundary.",
            dependencies=["Relational Database", "AI Orchestration", "Observability"],
            supporting_references=["Evolution.feature_changes", "Evolution.workflow_changes"],
        ),
        ArchitectureComponent(
            name="AI Orchestration",
            responsibility="Run model prompts, structured parsing, embedding retrieval, and evidence-bound reasoning.",
            why_it_exists="The project depends on prior evidence, opportunities, evolved features, and risk mitigation.",
            dependencies=["Vector Retrieval", "Prompt Registry", "Application API"],
            supporting_references=["Discovery.collections", "GapFinder.opportunities", "Critic.mitigation_strategies"],
        ),
        ArchitectureComponent(
            name="Relational Database",
            responsibility="Persist users, workflow state, plans, tasks, audit data, and generated outputs.",
            why_it_exists="Strategy must create queryable implementation, roadmap, deployment, and team artifacts.",
            dependencies=["Application API"],
            supporting_references=["Strategy requirement: existing SQLite database", "Critic.architecture_review"],
        ),
        ArchitectureComponent(
            name="Vector Retrieval",
            responsibility="Read existing embeddings and retrieve evidence context without recreating vectors.",
            why_it_exists="Discovery created evidence embeddings and Strategy is required to read FAISS only.",
            dependencies=["Discovery Evidence Store"],
            supporting_references=["Discovery.collections.evidence.embedding_id", "Strategy requirement: FAISS read-only"],
        ),
        ArchitectureComponent(
            name="Observability and Governance",
            responsibility="Track execution time, warnings, errors, costs, and risk mitigation progress.",
            why_it_exists="Critic identifies operational, security, privacy, cost, and readiness risks.",
            dependencies=["Application API", "Deployment Pipeline"],
            supporting_references=["Critic.execution_log", "Critic.readiness_scores", "Critic.security_issues"],
        ),
    ]
    return ArchitecturePlan(
        high_level_architecture=(
            f"{metadata.project_title} should use a layered architecture: client experience, application API, "
            "AI orchestration, relational persistence, read-only vector retrieval, and observability. "
            "This keeps implementation planning tied to previous-agent evidence and separates product workflows from model execution."
        ),
        component_architecture=components,
        service_architecture=[
            "FastAPI service boundary for validated request/response contracts.",
            "Domain engines for architecture, roadmap, technology, deployment, cost, team, and metrics.",
            "Persistence service for Strategy tables in the existing SQLite database.",
            "Prompt service loading system, developer, schema, and retry prompts from files.",
        ],
        data_flow=[
            "ASTRA creates shared project memory and claims.",
            "Discovery attaches evidence and embedding identifiers to claims.",
            "GapFinder converts evidence coverage into opportunities.",
            "Evolution turns opportunities into feature, technology, architecture, and workflow recommendations.",
            "Critic validates risks and mitigations.",
            "Strategy converts all prior outputs into architecture, roadmap, tasks, infrastructure, deployment, cost, team, and KPIs.",
        ],
        module_dependencies=[
            "StrategyRequest depends on ASTRA, Discovery, GapFinder, Evolution, and Critic schemas.",
            "StrategyService depends on validator, prompt, engines, database, and memory helpers.",
            "Workflow depends on Strategy after Critic completes successfully.",
        ],
        external_services=_external_services(request),
        database_architecture=[
            "Use existing SQLite for local persistence and Strategy tables.",
            "Store architecture, roadmap phases, tasks, deployment plan, and team plan as JSON snapshots.",
            "Keep FAISS as read-only evidence index and do not recreate embeddings.",
        ],
        agent_communication=[
            "Agents communicate through strict Pydantic outputs and shared_memory sections.",
            "Strategy receives no raw user input; it consumes CriticRequest plus CriticOutput.",
            "Workflow passes the latest shared_memory from each completed agent to the next output.",
        ],
        risk_adjustments=risk_adjustments,
        supporting_references=references,
    )


def _external_services(request: StrategyRequest) -> list[str]:
    source_types = sorted({item.source_type for collection in request.discovery_output.collections for item in collection.evidence})
    if not source_types:
        return ["No external service dependency is recommended beyond services already implied by prior outputs."]
    return [f"Prior Discovery evidence references {source_type}; production use should keep integrations optional and cached." for source_type in source_types]


def _core_references(request: StrategyRequest) -> list[str]:
    return [
        f"ASTRA:{request.astra_output.request_id}",
        f"Discovery:{request.discovery_output.request_id}",
        f"GapFinder:{request.gapfinder_output.request_id}",
        f"Evolution:{request.evolution_output.request_id}",
        f"Critic:{request.critic_output.request_id}",
    ]

