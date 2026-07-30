"""Deployment, infrastructure, and scalability planning for Strategy Agent."""

from agents.strategy.schema import DeploymentPlan, InfrastructurePlan, ScalabilityPlan, StrategyRequest


def generate_infrastructure_plan(request: StrategyRequest) -> InfrastructurePlan:
    """Generate infrastructure plan."""

    refs = ["Critic.readiness_scores", "Critic.security_issues", "Evolution.workflow_changes"]
    return InfrastructurePlan(
        development_environment=[
            "Python 3.11+ virtual environment with FastAPI, Pydantic v2, LangGraph, and langchain-core.",
            "Local SQLite database and read-only FAISS index path configured through environment variables.",
            "pytest suite with domain fixtures and schema validation.",
        ],
        production_environment=[
            "Containerized API runtime with separate application, storage, and observability configuration.",
            "Managed secrets and environment-specific configuration.",
            "Durable relational database when concurrency exceeds SQLite limits.",
        ],
        cloud_provider="Cloud-neutral baseline because previous agents do not select a specific provider.",
        docker="Use Docker for repeatable local, staging, and production runtime parity.",
        kubernetes="Defer Kubernetes until traffic, team size, or service count justifies orchestration overhead.",
        storage=["Relational database for workflow artifacts", "Object storage for generated reports or large documents when introduced", "Read-only vector index storage"],
        secrets_management="Use environment-specific secret stores; never commit provider keys or model credentials.",
        logging="Structured logs for execution time, architecture generation, roadmap generation, task count, warnings, and errors.",
        monitoring="Track latency, error rates, model/API cost, database growth, evidence coverage, and risk mitigation completion.",
        backups="Back up relational data before production deploys and on a scheduled retention policy.",
        supporting_references=refs,
    )


def generate_deployment_plan(request: StrategyRequest) -> DeploymentPlan:
    """Generate deployment plan."""

    return DeploymentPlan(
        local_development=[
            "Run FastAPI locally with environment variables for database and FAISS paths.",
            "Execute pytest before merging Strategy changes.",
            "Use local SQLite fixtures for reproducible domain tests.",
        ],
        staging=[
            "Deploy the containerized API with production-like configuration.",
            "Run schema, workflow, and domain regression tests against staging.",
            "Validate observability, rollback, and database migration behavior.",
        ],
        production=[
            "Promote only after Critic risks marked production-blocking are mitigated.",
            "Enable monitoring alerts before release.",
            "Run smoke tests for ASTRA through Strategy workflow execution.",
        ],
        ci_cd_pipeline=[
            "Install dependencies.",
            "Run formatting and test checks.",
            "Run Pydantic schema import checks.",
            "Build container image.",
            "Deploy to staging.",
            "Promote to production after approval and smoke tests.",
        ],
        rollback_strategy=[
            "Keep previous deployable image available.",
            "Use backward-compatible database changes.",
            "Restore latest database backup if persistence migration fails.",
            "Disable Strategy endpoint through routing or feature flag if needed.",
        ],
        supporting_references=["Critic.mitigation_strategies", "Critic.readiness_scores"],
    )


def generate_scalability_plan(request: StrategyRequest) -> ScalabilityPlan:
    """Generate scalability plan."""

    return ScalabilityPlan(
        caching=["Cache Discovery/evidence reads and repeated structured planning inputs.", "Use shared cache only when multiple API instances are deployed."],
        horizontal_scaling=["Keep API stateless except for database and vector index access.", "Scale API replicas behind a load balancer after production traffic grows."],
        database_scaling=["Start with SQLite for current build.", "Move to a production relational database for concurrent users, larger datasets, and backups."],
        load_balancing=["Use managed load balancing once more than one API replica exists."],
        background_workers=["Move long-running evidence processing, report generation, or model-heavy tasks into workers."],
        queues=["Introduce a queue when workflow runs exceed interactive response budgets or need retries."],
        streaming=["Add streaming only for user-visible long-running generation status; current Strategy output can remain request/response."],
        supporting_references=["Critic.architecture_review", "Evolution.workflow_changes", "Critic.cost_estimates"],
    )

